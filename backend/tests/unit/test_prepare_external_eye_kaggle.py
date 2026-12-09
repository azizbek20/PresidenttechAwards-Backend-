"""Unit tests for ``eval/prepare_external_eye_kaggle.py``. Tiny synthetic zips only."""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import random
import sys
import zipfile
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest
from PIL import Image

BACKEND = Path(__file__).resolve().parents[2]
SCRIPT = BACKEND / "eval" / "prepare_external_eye_kaggle.py"
MODNAME = "prepare_external_eye_kaggle"
COLUMNS = ["image_path", "true_code", "proxy", "source_class", "sha256"]


@pytest.fixture
def prep() -> Iterator[ModuleType]:
    spec = importlib.util.spec_from_file_location(MODNAME, SCRIPT)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[MODNAME] = module
    try:
        spec.loader.exec_module(module)
        yield module
    finally:
        sys.modules.pop(MODNAME, None)


def _img(seed: int, side: int = 64, quality: int = 92) -> bytes:
    """Random 8x8 blocks scaled up: distinct seeds give far-apart average hashes."""
    rng = random.Random(seed)
    small = Image.new("RGB", (8, 8))
    small.putdata([(rng.randrange(256),) * 3 for _ in range(64)])
    buf = io.BytesIO()
    small.resize((side, side), Image.Resampling.NEAREST).save(buf, "JPEG", quality=quality)
    return buf.getvalue()


def _zip(path: Path, members: dict[str, bytes]) -> Path:
    with zipfile.ZipFile(path, "w") as zf:
        for name, data in members.items():
            zf.writestr(name, data)
    return path


def _zips(tmp_path: Path, cataract: dict[str, bytes], conj: dict[str, bytes]) -> dict[str, Path]:
    return {
        "cataract": _zip(tmp_path / "cataract.zip", cataract),
        "conjunctivitis": _zip(tmp_path / "conj.zip", conj),
    }


def _run(prep: ModuleType, zips: dict[str, Path], out: Path, *extra: str) -> int:
    return prep.main(
        [
            "--cataract-zip",
            str(zips["cataract"]),
            "--conjunctivitis-zip",
            str(zips["conjunctivitis"]),
            "--out-dir",
            str(out),
            "--min-side",
            "40",
            *extra,
        ]
    )


def _labels(out: Path) -> list[dict[str, str]]:
    with (out / "labels.csv").open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == COLUMNS
        return list(reader)


def test_label_map_is_fixed(prep: ModuleType) -> None:
    assert prep.label_for("cataract", "processed_images/train/cataract/a.jpg") == "cataract"
    assert prep.label_for("cataract", "processed_images/test/normal/b.png") == "normal"
    assert prep.label_for("conjunctivitis", "Dataset/Effected/c.jpeg") == "conjunctivitis"
    assert prep.label_for("conjunctivitis", "Dataset/Normal/d.jpg") == "normal"
    assert prep.label_for("conjunctivitis", "Dataset/Other/e.jpg") is None
    assert prep.label_for("cataract", "processed_images/train/cataract/notes.txt") is None
    assert prep.label_for("cataract", "__MACOSX/processed_images/train/cataract/._a.jpg") is None


def test_exact_duplicates_and_cross_class_conflicts(prep: ModuleType, tmp_path: Path) -> None:
    dup, conflict = _img(1), _img(2)
    zips = _zips(
        tmp_path,
        {
            "p/train/cataract/a.jpg": dup,
            "p/test/cataract/a_copy.jpg": dup,  # same bytes, same class: keep one
            "p/train/cataract/x.jpg": conflict,
            "p/train/normal/n1.jpg": _img(3),
        },
        {
            "Dataset/Normal/x_again.jpg": conflict,  # same bytes as a cataract: drop all copies
            "Dataset/Effected/e1.jpg": _img(4),
        },
    )
    assert _run(prep, zips, tmp_path / "out") == 0
    rows = _labels(tmp_path / "out")
    shas = [r["sha256"] for r in rows]
    assert len(shas) == len(set(shas))
    assert hashlib.sha256(conflict).hexdigest() not in shas
    assert Counter(r["true_code"] for r in rows) == {"cataract": 1, "normal": 1, "conjunctivitis": 1}


def test_near_duplicates_dropped_within_and_across_classes(
    prep: ModuleType, tmp_path: Path
) -> None:
    zips = _zips(
        tmp_path,
        {
            "p/train/cataract/a.jpg": _img(10, quality=95),
            "p/train/cataract/a_reencoded.jpg": _img(10, quality=60),  # same picture
            "p/train/cataract/b.jpg": _img(11, quality=95),
            "p/train/normal/b_small.jpg": _img(11, side=32),  # same picture, other class, too small
            "p/train/normal/c.jpg": _img(12),
        },
        {"Dataset/Effected/d.jpg": _img(13)},
    )
    assert _run(prep, zips, tmp_path / "out") == 0
    rows = _labels(tmp_path / "out")
    # a kept once; b and b_small conflict across classes before the size filter: both gone.
    assert Counter(r["true_code"] for r in rows) == {"cataract": 1, "normal": 1, "conjunctivitis": 1}
    kept = {r["sha256"] for r in rows}
    assert hashlib.sha256(_img(11, quality=95)).hexdigest() not in kept


def test_images_below_min_side_are_excluded(prep: ModuleType, tmp_path: Path) -> None:
    zips = _zips(
        tmp_path,
        {"p/train/cataract/big.jpg": _img(20, side=64), "p/train/cataract/tiny.jpg": _img(21, side=24)},
        {"Dataset/Normal/n.jpg": _img(22, side=64)},
    )
    assert _run(prep, zips, tmp_path / "out") == 0
    rows = _labels(tmp_path / "out")
    assert hashlib.sha256(_img(21, side=24)).hexdigest() not in {r["sha256"] for r in rows}
    assert len(rows) == 2


def test_sample_is_reproducible_and_capped(prep: ModuleType, tmp_path: Path) -> None:
    cat = {f"p/train/cataract/{i}.jpg": _img(100 + i) for i in range(9)}
    conj = {f"Dataset/Effected/{i}.jpg": _img(200 + i) for i in range(2)}
    zips = _zips(tmp_path, cat, conj)
    assert _run(prep, zips, tmp_path / "a", "--per-class", "5", "--seed", "7") == 0
    assert _run(prep, zips, tmp_path / "b", "--per-class", "5", "--seed", "7") == 0
    assert _run(prep, zips, tmp_path / "c", "--per-class", "5", "--seed", "8") == 0
    a, b, c = (_labels(tmp_path / d) for d in "abc")
    assert a == b
    assert {r["sha256"] for r in a} != {r["sha256"] for r in c}
    assert Counter(r["true_code"] for r in a) == {"cataract": 5, "conjunctivitis": 2}


def test_csv_rows_point_at_renamed_copies(prep: ModuleType, tmp_path: Path) -> None:
    secret = "p/train/cataract/SECRET_ORIGINAL_NAME.jpg"
    zips = _zips(tmp_path, {secret: _img(30)}, {"Dataset/Normal/n.jpg": _img(31)})
    out = tmp_path / "out"
    assert _run(prep, zips, out) == 0
    rows = _labels(out)
    for row in rows:
        path = out / row["image_path"]
        assert not Path(row["image_path"]).is_absolute()
        assert path.is_file()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
        assert "SECRET_ORIGINAL_NAME" not in row["image_path"]
        assert row["proxy"] == "false"
    sources = {r["true_code"]: r["source_class"] for r in rows}
    assert sources == {"cataract": "kaggle-cataract/cataract", "normal": "kaggle-conjunctivitis/Normal"}


def test_missing_zip_returns_2(prep: ModuleType, tmp_path: Path) -> None:
    zips = {"cataract": tmp_path / "nope.zip", "conjunctivitis": tmp_path / "nope2.zip"}
    assert _run(prep, zips, tmp_path / "out") == 2
    assert not (tmp_path / "out" / "labels.csv").exists()

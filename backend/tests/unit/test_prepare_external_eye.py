"""Unit tests for ``eval/prepare_external_eye_mendeley.py``. Local synthetic images only."""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import io
import sys
import zipfile
from collections import Counter
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest
from PIL import Image

BACKEND = Path(__file__).resolve().parents[2]
SCRIPT = BACKEND / "eval" / "prepare_external_eye_mendeley.py"
MODNAME = "prepare_external_eye_mendeley"

EXPECTED_CLASSES = ("Cataract", "Conjunctivitis", "Eyelid", "Normal", "Uveitis")
EXPECTED_COLUMNS = ["image_path", "true_code", "proxy", "source_class", "sha256"]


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


def _make_jpeg(seed: int, size: tuple[int, int] = (32, 32), fmt: str = "JPEG") -> bytes:
    """Create a tiny deterministic synthetic image whose bytes and aHash vary with ``seed``."""
    width, height = size
    img = Image.new("RGB", (width, height))
    px = img.load()
    assert px is not None
    for y in range(height):
        for x in range(width):
            r = ((x * (seed + 3) + y * (seed * 2 + 5) + seed * 17) * 29) % 256
            g = ((x * (seed * 3 + 7) - y * (seed + 11) + seed * 31) * 19) % 256
            b = (((x ^ y) * (seed + 13) + seed * 43) * 13) % 256
            px[x, y] = (r, g, b)
    buf = io.BytesIO()
    if fmt == "JPEG":
        img.save(buf, format="JPEG", quality=92)
    else:
        img.save(buf, format=fmt)
    return buf.getvalue()


def _build_synthetic_tree(root: Path, per_class: dict[str, int], *, start_seed: int = 1) -> Path:
    seed = start_seed
    for cls in EXPECTED_CLASSES:
        folder = root / cls
        folder.mkdir(parents=True, exist_ok=True)
        for idx in range(per_class.get(cls, 0)):
            (folder / f"{idx + 1}.jpg").write_bytes(_make_jpeg(seed))
            seed += 1
    return root


# --------------------------------------------------------------------------
# docstring and constants
# --------------------------------------------------------------------------
def test_docstring_notes_no_patient_id(prep: ModuleType) -> None:
    doc = (prep.__doc__ or "").lower()
    assert "patient" in doc
    assert "10.17632/n9zp473wfw.2" in doc
    assert "cc by 4.0" in doc


def test_label_mapping_matches_spec(prep: ModuleType) -> None:
    assert prep.LABEL_MAP == {
        "Cataract": ("cataract", False),
        "Conjunctivitis": ("conjunctivitis", False),
        "Eyelid": ("ptosis", True),
        "Normal": ("normal", False),
        "Uveitis": ("out_of_catalogue", False),
    }
    assert tuple(prep.CSV_COLUMNS) == tuple(EXPECTED_COLUMNS)
    assert prep.DEFAULT_SEED == 20261208
    assert prep.DEFAULT_PER_CLASS == 100
    assert prep.DEFAULT_UVEITIS_PER_CLASS == 50


# --------------------------------------------------------------------------
# augmented detection and perceptual hash
# --------------------------------------------------------------------------
@pytest.mark.parametrize(
    "name,expected",
    [
        ("aug_751.jpg", True),
        ("AUG_12.JPEG", True),
        ("Aug_0.png", True),
        ("109.jpg", False),
        ("106(1).jpg", False),
        ("my_aug_1.jpg", False),
    ],
)
def test_is_augmented_name(prep: ModuleType, name: str, expected: bool) -> None:
    assert prep.is_augmented_name(name) is expected


def test_average_hash_identical_and_near_duplicate(prep: ModuleType) -> None:
    raw = _make_jpeg(42, size=(64, 64))
    img_a = Image.open(io.BytesIO(raw))
    # Re-encode at slightly lower JPEG quality -> near-identical perceptual hash.
    buf = io.BytesIO()
    img_a.save(buf, format="JPEG", quality=60)
    img_b = Image.open(io.BytesIO(buf.getvalue()))
    img_other = Image.open(io.BytesIO(_make_jpeg(999, size=(64, 64))))

    ha = prep.average_hash(img_a)
    hb = prep.average_hash(img_b)
    ho = prep.average_hash(img_other)
    assert prep.hamming_distance(ha, ha) == 0
    assert prep.hamming_distance(ha, hb) <= 2
    assert prep.hamming_distance(ha, ho) > 4


# --------------------------------------------------------------------------
# folder discovery and safe zip extraction
# --------------------------------------------------------------------------
def test_find_class_root_direct_and_nested(prep: ModuleType, tmp_path: Path) -> None:
    direct = _build_synthetic_tree(tmp_path / "direct", {c: 1 for c in EXPECTED_CLASSES})
    assert prep.find_class_root(direct) == direct

    nested_parent = tmp_path / "nested"
    nested_inner = _build_synthetic_tree(
        nested_parent / "Mendeley Eye Dataset", {c: 1 for c in EXPECTED_CLASSES}
    )
    assert prep.find_class_root(nested_parent) == nested_inner


def test_find_class_root_rejects_missing_class(prep: ModuleType, tmp_path: Path) -> None:
    for cls in EXPECTED_CLASSES[:-1]:
        (tmp_path / cls).mkdir()
    with pytest.raises(ValueError, match="Uveitis"):
        prep.find_class_root(tmp_path)


def test_find_class_root_rejects_unexpected_extra_folder(
    prep: ModuleType, tmp_path: Path
) -> None:
    root = _build_synthetic_tree(tmp_path / "ds", {c: 1 for c in EXPECTED_CLASSES})
    (root / "UnexpectedClass").mkdir()
    with pytest.raises(ValueError, match="UnexpectedClass"):
        prep.find_class_root(root)


def test_extract_zip_safe_rejects_path_traversal(prep: ModuleType, tmp_path: Path) -> None:
    zpath = tmp_path / "evil.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        zf.writestr("../escape.txt", "nope")
    with pytest.raises(ValueError, match="unsafe"):
        prep.extract_zip_safe(zpath, tmp_path / "out")


# --------------------------------------------------------------------------
# scan_and_clean: augmented removal, exact dedup, cross-class label conflicts
# --------------------------------------------------------------------------
def test_scan_and_clean_drops_aug_exact_dups_and_label_conflicts(
    prep: ModuleType, tmp_path: Path
) -> None:
    root = _build_synthetic_tree(tmp_path / "ds", {c: 2 for c in EXPECTED_CLASSES})

    # 1. Augmented copy -> dropped
    (root / "Cataract" / "aug_900.jpg").write_bytes(_make_jpeg(500))
    # 2. Within-class exact SHA-256 duplicate -> keep first sorted filename, drop second
    dup_bytes = _make_jpeg(600)
    (root / "Cataract" / "a_first.jpg").write_bytes(dup_bytes)
    (root / "Cataract" / "z_second.JPG").write_bytes(dup_bytes)
    # 3. Cross-class SHA-256 label conflict -> drop ALL copies from every class
    conflict_bytes = _make_jpeg(700)
    (root / "Conjunctivitis" / "conflict_c.jpg").write_bytes(conflict_bytes)
    (root / "Uveitis" / "conflict_u.jpg").write_bytes(conflict_bytes)
    (root / "Uveitis" / "conflict_u_copy.jpg").write_bytes(conflict_bytes)
    # 4. Non-image and unreadable files -> skipped and counted
    (root / "Normal" / "readme.txt").write_text("ignore", encoding="utf-8")
    (root / "Eyelid" / "broken.jpg").write_bytes(b"not-a-valid-image")

    result = prep.scan_and_clean(root)

    assert result.counts_raw == {
        "Cataract": 5,
        "Conjunctivitis": 3,
        "Eyelid": 3,
        "Normal": 2,
        "Uveitis": 4,
    }
    assert result.counts_augmented_removed["Cataract"] == 1
    assert sum(result.counts_augmented_removed.values()) == 1
    assert result.counts_non_image_skipped["Normal"] == 1
    assert result.counts_unreadable_skipped["Eyelid"] == 1

    # Exact duplicate: 1 dropped in Cataract; a_first.jpg kept, z_second.JPG dropped.
    assert result.exact_duplicates_removed == 1
    assert result.exact_duplicates_by_class["Cataract"] == 1
    cat_names = sorted(r.path.name for r in result.originals if r.source_class == "Cataract")
    assert "a_first.jpg" in cat_names
    assert "z_second.JPG" not in cat_names
    assert "aug_900.jpg" not in cat_names

    # Cross-class label conflict: 1 conflicting hash, all 3 files removed.
    conflict_sha = hashlib.sha256(conflict_bytes).hexdigest()
    assert result.label_conflict_hashes == 1
    assert result.label_conflicts_removed == 3
    assert result.label_conflicts_by_class["Conjunctivitis"] == 1
    assert result.label_conflicts_by_class["Uveitis"] == 2
    assert all(r.sha256 != conflict_sha for r in result.originals)

    assert result.counts_clean == {
        "Cataract": 3,
        "Conjunctivitis": 2,
        "Eyelid": 2,
        "Normal": 2,
        "Uveitis": 2,
    }


def test_detect_near_duplicates_reports_reencoded_pair(
    prep: ModuleType, tmp_path: Path
) -> None:
    root = _build_synthetic_tree(tmp_path / "ds", {c: 1 for c in EXPECTED_CLASSES})
    base_bytes = _make_jpeg(808, size=(64, 64))
    reenc = io.BytesIO()
    Image.open(io.BytesIO(base_bytes)).save(reenc, format="JPEG", quality=55)
    (root / "Eyelid" / "orig.jpg").write_bytes(base_bytes)
    (root / "Eyelid" / "reenc.jpg").write_bytes(reenc.getvalue())

    cleaned = prep.scan_and_clean(root)
    assert cleaned.counts_clean["Eyelid"] == 3  # distinct SHA-256 bytes
    stats = prep.detect_near_duplicates(cleaned.originals, threshold=4)
    assert stats["Eyelid"]["near_dup_pairs"] >= 1


# --------------------------------------------------------------------------
# stratified sampling reproducibility and CSV format
# --------------------------------------------------------------------------
def test_stratified_sample_is_reproducible_with_fixed_seed(
    prep: ModuleType, tmp_path: Path
) -> None:
    root = _build_synthetic_tree(tmp_path / "ds", {c: 8 for c in EXPECTED_CLASSES})
    cleaned = prep.scan_and_clean(root)

    s1 = prep.stratified_sample(cleaned.originals, per_class=4, uveitis_per_class=2, seed=20261208)
    s2 = prep.stratified_sample(cleaned.originals, per_class=4, uveitis_per_class=2, seed=20261208)
    s_other = prep.stratified_sample(
        cleaned.originals, per_class=4, uveitis_per_class=2, seed=99999
    )

    assert [(r.source_class, r.path.name, r.sha256) for r in s1] == [
        (r.source_class, r.path.name, r.sha256) for r in s2
    ]
    assert [r.path.name for r in s1] != [r.path.name for r in s_other]
    counts = Counter(r.source_class for r in s1)
    assert counts == {
        "Cataract": 4,
        "Conjunctivitis": 4,
        "Eyelid": 4,
        "Normal": 4,
        "Uveitis": 2,
    }


def test_stratified_sample_raises_when_pool_too_small(
    prep: ModuleType, tmp_path: Path
) -> None:
    root = _build_synthetic_tree(tmp_path / "ds", {c: 2 for c in EXPECTED_CLASSES})
    cleaned = prep.scan_and_clean(root)
    with pytest.raises(ValueError, match="Cataract"):
        prep.stratified_sample(cleaned.originals, per_class=3, uveitis_per_class=1, seed=1)


def test_main_writes_expected_csv_columns_and_values(
    prep: ModuleType, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    ds_root = _build_synthetic_tree(tmp_path / "raw" / "eye", {c: 5 for c in EXPECTED_CLASSES})
    (ds_root / "Eyelid" / "aug_1.jpg").write_bytes(_make_jpeg(901))
    out_csv = tmp_path / "labels.csv"

    rc = prep.main(
        [
            "--input",
            str(tmp_path / "raw"),
            "--out",
            str(out_csv),
            "--per-class",
            "3",
            "--uveitis-per-class",
            "2",
            "--seed",
            "20261208",
        ]
    )
    assert rc == 0
    assert out_csv.is_file()

    with out_csv.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        assert reader.fieldnames == EXPECTED_COLUMNS
        rows = list(reader)

    assert len(rows) == 3 * 4 + 2
    by_code = Counter(r["true_code"] for r in rows)
    assert by_code == {
        "cataract": 3,
        "conjunctivitis": 3,
        "ptosis": 3,
        "normal": 3,
        "out_of_catalogue": 2,
    }
    for row in rows:
        expected_proxy = "true" if row["true_code"] == "ptosis" else "false"
        assert row["proxy"] == expected_proxy
        img_path = out_csv.parent / row["image_path"]
        assert not Path(row["image_path"]).is_absolute()
        assert img_path.is_file()
        assert row["sha256"] == hashlib.sha256(img_path.read_bytes()).hexdigest()
        assert not img_path.name.startswith("aug_")

    stdout = capsys.readouterr().out.lower()
    assert "patient" in stdout
    assert "20261208" in stdout


def test_main_accepts_local_zip(prep: ModuleType, tmp_path: Path) -> None:
    src = _build_synthetic_tree(tmp_path / "src" / "Dataset", {c: 3 for c in EXPECTED_CLASSES})
    zpath = tmp_path / "dataset.zip"
    with zipfile.ZipFile(zpath, "w") as zf:
        for file_path in sorted(src.rglob("*.jpg")):
            zf.write(file_path, file_path.relative_to(tmp_path / "src"))

    out_csv = tmp_path / "out" / "labels.csv"
    rc = prep.main(
        [
            "--zip",
            str(zpath),
            "--extract-dir",
            str(tmp_path / "extracted"),
            "--out",
            str(out_csv),
            "--per-class",
            "2",
            "--uveitis-per-class",
            "1",
        ]
    )
    assert rc == 0
    with out_csv.open(newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    assert len(rows) == 9

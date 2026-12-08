"""Prepare two Kaggle external-eye datasets into a labels CSV. Local files only.

Why these two: the Mendeley set (``prepare_external_eye_mendeley.py``) is web
thumbnails, and 96% of its sample is below the production 300 px minimum
(``app.inference.quality.MIN_SIDE_PX``), so almost nothing would reach Claude.

Sources (download them yourself with the Kaggle CLI, then pass the zips):

* ``nandanp6/cataract-image-dataset``: folders ``cataract`` and ``normal``,
  images scraped from Bing. Kaggle licence field: "copyright-authors".
* ``revengerdna/conjunctivitis-dataset``: folders ``Effected`` and ``Normal``.
  Kaggle licence field: MIT. Origin of the images is not documented.

Use them for internal measurement only: no training, no redistribution. There
is no ``patient_id`` and no expert grading per image, so the result is a smoke
test, not evidence of clinical accuracy. No ptosis class exists in either set.

Steps: exact duplicates (SHA-256) are kept once; the same bytes under two
labels are dropped everywhere; near-duplicates (8x8 average hash, Hamming
distance <= threshold) are kept once within a label and dropped everywhere
across labels (checked before the size filter, so a small copy under another
label still counts); then images below ``--min-side`` are removed; then a
seeded sample of ``--per-class`` per label is copied out under SHA-based names,
so original file names never reach the CSV. Run from ``backend/``::

    python eval/prepare_external_eye_kaggle.py \\
        --cataract-zip eval/data/kaggle_cataract/cataract-image-dataset.zip \\
        --conjunctivitis-zip eval/data/kaggle_conjunctivitis/conjunctivitis-dataset.zip \\
        --out-dir eval/data/external_eye_kaggle
"""

import argparse
import csv
import hashlib
import io
import random
import sys
import zipfile
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

from PIL import Image

EVAL_DIR = Path(__file__).resolve().parent
for _p in (str(EVAL_DIR), str(EVAL_DIR.parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app.inference.quality import MIN_SIDE_PX  # noqa: E402
from prepare_external_eye_mendeley import average_hash, hamming_distance  # noqa: E402

DEFAULT_SEED = 20261208
DEFAULT_PER_CLASS = 100
DEFAULT_AHASH_THRESHOLD = 4
CSV_COLUMNS = ("image_path", "true_code", "proxy", "source_class", "sha256")
IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png")

#: Fixed label map: zip role -> {parent folder name -> true_code}.
LABEL_MAP: dict[str, dict[str, str]] = {
    "cataract": {"cataract": "cataract", "normal": "normal"},
    "conjunctivitis": {"Effected": "conjunctivitis", "Normal": "normal"},
}


@dataclass(frozen=True)
class Candidate:
    role: str
    member: str
    code: str
    sha256: str
    short_side: int
    ahash: int

    @property
    def source_class(self) -> str:
        return f"kaggle-{self.role}/{self.member.split('/')[-2]}"


def label_for(role: str, member: str) -> str | None:
    parts = member.split("/")
    if len(parts) < 2 or "__MACOSX" in parts or not parts[-1].lower().endswith(IMAGE_SUFFIXES):
        return None
    return LABEL_MAP[role].get(parts[-2])


def scan(zips: dict[str, Path]) -> tuple[list[Candidate], Counter[str]]:
    found: list[Candidate] = []
    stats: Counter[str] = Counter()
    for role, path in zips.items():
        with zipfile.ZipFile(path) as zf:
            for info in zf.infolist():
                code = None if info.is_dir() else label_for(role, info.filename)
                if code is None:
                    continue
                data = zf.read(info)
                try:
                    with Image.open(io.BytesIO(data)) as img:
                        img.load()
                        side, ahash = min(img.size), average_hash(img)
                except Exception:  # noqa: BLE001 - a broken file is skipped, not fatal
                    stats["unreadable"] += 1
                    continue
                stats["scanned"] += 1
                sha = hashlib.sha256(data).hexdigest()
                found.append(Candidate(role, info.filename, code, sha, side, ahash))
    return found, stats


def clean(
    found: list[Candidate], min_side: int, threshold: int
) -> tuple[list[Candidate], Counter[str]]:
    stats: Counter[str] = Counter()
    by_sha: dict[str, list[Candidate]] = defaultdict(list)
    for cand in found:
        by_sha[cand.sha256].append(cand)
    unique: list[Candidate] = []
    for sha in sorted(by_sha):
        copies = sorted(by_sha[sha], key=lambda c: (c.role, c.member))
        if len({c.code for c in copies}) > 1:
            stats["exact_conflict_images"] += len(copies)
            continue
        stats["exact_duplicates"] += len(copies) - 1
        unique.append(copies[0])

    kept: list[Candidate] = []
    conflicted: set[str] = set()
    for cand in unique:  # sorted by sha: deterministic
        near = [k for k in kept if hamming_distance(k.ahash, cand.ahash) <= threshold]
        if not near:
            kept.append(cand)
            continue
        others = [k for k in near if k.code != cand.code]
        if others:
            conflicted.update(k.sha256 for k in others)
            stats["near_conflict_images"] += 1
        else:
            stats["near_duplicates"] += 1
    stats["near_conflict_images"] += len(conflicted)
    kept = [k for k in kept if k.sha256 not in conflicted]

    big = [k for k in kept if k.short_side >= min_side]
    stats["below_min_side"] = len(kept) - len(big)
    return big, stats


def sample(cands: list[Candidate], per_class: int, seed: int) -> list[Candidate]:
    rng = random.Random(seed)
    by_code: dict[str, list[Candidate]] = defaultdict(list)
    for cand in sorted(cands, key=lambda c: c.sha256):
        by_code[cand.code].append(cand)
    chosen: list[Candidate] = []
    for code in sorted(by_code):
        pool = by_code[code]
        chosen += sorted(rng.sample(pool, min(per_class, len(pool))), key=lambda c: c.sha256)
    return chosen


def write_outputs(chosen: list[Candidate], zips: dict[str, Path], out_dir: Path) -> Path:
    rows = []
    for role, path in zips.items():
        mine = [c for c in chosen if c.role == role]
        if not mine:
            continue
        with zipfile.ZipFile(path) as zf:
            for cand in mine:
                data = zf.read(cand.member)
                if hashlib.sha256(data).hexdigest() != cand.sha256:
                    raise RuntimeError(f"{cand.member} changed while preparing")
                rel = Path("images") / cand.code / f"{cand.sha256[:16]}{Path(cand.member).suffix.lower()}"
                (out_dir / rel).parent.mkdir(parents=True, exist_ok=True)
                (out_dir / rel).write_bytes(data)
                rows.append((rel.as_posix(), cand.code, "false", cand.source_class, cand.sha256))
    rows.sort(key=lambda r: (r[1], r[4]))
    csv_path = out_dir / "labels.csv"
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(CSV_COLUMNS)
        writer.writerows(rows)
    return csv_path


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    ap.add_argument("--cataract-zip", type=Path, required=True)
    ap.add_argument("--conjunctivitis-zip", type=Path, required=True)
    ap.add_argument("--out-dir", type=Path, required=True)
    ap.add_argument("--per-class", type=int, default=DEFAULT_PER_CLASS)
    ap.add_argument("--seed", type=int, default=DEFAULT_SEED)
    ap.add_argument("--min-side", type=int, default=MIN_SIDE_PX)
    ap.add_argument("--ahash-threshold", type=int, default=DEFAULT_AHASH_THRESHOLD)
    args = ap.parse_args(argv)

    zips = {"cataract": args.cataract_zip, "conjunctivitis": args.conjunctivitis_zip}
    for role, path in zips.items():
        if not zipfile.is_zipfile(path):
            print(f"{role}: {path} is missing or not a zip")
            return 2

    found, scan_stats = scan(zips)
    kept, clean_stats = clean(found, args.min_side, args.ahash_threshold)
    chosen = sample(kept, args.per_class, args.seed)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = write_outputs(chosen, zips, args.out_dir)

    print(f"Scanned {scan_stats['scanned']} labelled images ({scan_stats['unreadable']} unreadable)")
    for key in (
        "exact_duplicates",
        "exact_conflict_images",
        "near_duplicates",
        "near_conflict_images",
        "below_min_side",
    ):
        print(f"  removed {key}: {clean_stats[key]}")
    print(f"Usable (>= {args.min_side} px): {dict(sorted(Counter(k.code for k in kept).items()))}")
    print(f"Sampled (seed {args.seed}): {dict(sorted(Counter(c.code for c in chosen).items()))}")
    print("No patient_id in either dataset: no patient-level split is possible.")
    print(f"Wrote {csv_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Prepare the Mendeley external-eye dataset (v2) into a labels CSV. Local files only.

Dataset: "Image Dataset on Eye Diseases Classification (Uveitis, Conjunctivitis,
Cataract, Eyelid) with Symptoms and SMOTE Validation", version 2, DOI
``10.17632/n9zp473wfw.2``, licence CC BY 4.0 (Abu Kowshir Bitto and Marzia Ahmed,
Daffodil International University).

Important dataset limitations (from the Mendeley page):
* **No ``patient_id`` exists in this dataset**, so no patient-level split is
  possible. Do not use a random split to claim generalization across patients.
* Images were collected from online Google search results and checked by one
  professor from Bangladesh Eye Hospital, not graded independently per image.
* ``Eyelid`` ("eyelid drooping") is mapped to ``ptosis`` as a **proxy**
  (``proxy=true``); its description also notes swelling, irritation, and lumps.
* ``Uveitis`` is not in the 21-code ``external_eye`` catalogue and is mapped to
  ``out_of_catalogue`` so evaluators report it separately without counting it as
  a miss.
* The zip stores the pre-SMOTE folders (SMOTE runs in memory inside the bundled
  notebook), but 4 of the 5 folders contain augmented files prefixed with
  ``aug_``. Those files are excluded by default so only original files are kept.

Example (run from ``backend/``)::

    python eval/prepare_external_eye_mendeley.py \\
        --input eval/data/external_eye_mendeley/raw \\
        --out eval/data/external_eye_mendeley/labels.csv
"""

import argparse
import csv
import hashlib
import io
import os
import random
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, UnidentifiedImageError

# No `from __future__ import annotations`: tests load this script by path via
# importlib without always keeping it registered across reloads.

DATASET_DOI = "10.17632/n9zp473wfw.2"
DATASET_LICENCE = "CC BY 4.0"
DEFAULT_SEED = 20261208
DEFAULT_PER_CLASS = 100
DEFAULT_UVEITIS_PER_CLASS = 50
DEFAULT_AHASH_THRESHOLD = 4

CSV_COLUMNS = ("image_path", "true_code", "proxy", "source_class", "sha256")
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png"}

#: Fixed label mapping: source folder -> (true_code, proxy).
LABEL_MAP: dict[str, tuple[str, bool]] = {
    "Cataract": ("cataract", False),
    "Conjunctivitis": ("conjunctivitis", False),
    "Eyelid": ("ptosis", True),
    "Normal": ("normal", False),
    "Uveitis": ("out_of_catalogue", False),
}

_IGNORED_DIRS = {"__MACOSX"}


@dataclass(frozen=True)
class ImageRecord:
    path: Path
    source_class: str
    true_code: str
    proxy: bool
    sha256: str
    ahash: int
    width: int
    height: int


@dataclass(frozen=True)
class CleanResult:
    originals: list[ImageRecord]
    counts_raw: dict[str, int]
    counts_augmented_removed: dict[str, int]
    counts_non_image_skipped: dict[str, int]
    counts_unreadable_skipped: dict[str, int]
    exact_duplicates_removed: int
    exact_duplicates_by_class: dict[str, int]
    label_conflict_hashes: int
    label_conflicts_removed: int
    label_conflicts_by_class: dict[str, int]
    counts_clean: dict[str, int]


def is_augmented_name(name: str) -> bool:
    """Return True for augmented copies identified by the ``aug_`` filename prefix."""
    return name.lower().startswith("aug_")


def average_hash(img: Image.Image, hash_size: int = 8) -> int:
    """Compute an ``hash_size x hash_size`` average perceptual hash using Pillow only."""
    gray = img.convert("L").resize((hash_size, hash_size), Image.Resampling.LANCZOS)
    pixels = list(gray.getdata())
    mean = sum(pixels) / len(pixels)
    bits = 0
    for value in pixels:
        bits = (bits << 1) | (1 if value >= mean else 0)
    return bits


def hamming_distance(a: int, b: int) -> int:
    """Bitwise Hamming distance between two integer perceptual hashes."""
    return (a ^ b).bit_count()


def sha256_file(path: Path) -> str:
    """Return lowercase hex SHA-256 digest of ``path``."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _visible_subdirs(directory: Path) -> list[Path]:
    return sorted(
        p
        for p in directory.iterdir()
        if p.is_dir() and p.name not in _IGNORED_DIRS and not p.name.startswith(".")
    )


def _validate_class_dir(candidate: Path) -> None:
    expected = set(LABEL_MAP)
    found = {p.name for p in _visible_subdirs(candidate)}
    missing = sorted(expected - found)
    extra = sorted(found - expected)
    if missing:
        raise ValueError(f"{candidate}: missing expected class folder(s): {', '.join(missing)}")
    if extra:
        raise ValueError(f"{candidate}: unexpected extra folder(s): {', '.join(extra)}")


def find_class_root(input_dir: Path) -> Path:
    """Locate the folder directly containing the 5 fixed Mendeley class folders."""
    root = Path(input_dir)
    if not root.is_dir():
        raise ValueError(f"{root} is not a directory")

    subdirs = _visible_subdirs(root)
    names = {p.name for p in subdirs}
    expected = set(LABEL_MAP)
    if names & expected:
        _validate_class_dir(root)
        return root

    matches = [d for d in subdirs if {p.name for p in _visible_subdirs(d)} & expected]
    if len(matches) == 1:
        _validate_class_dir(matches[0])
        return matches[0]
    if len(matches) > 1:
        listed = ", ".join(m.name for m in matches)
        raise ValueError(f"{root}: ambiguous dataset subdirectories: {listed}")
    missing = ", ".join(sorted(expected))
    raise ValueError(f"{root}: missing expected class folder(s): {missing}")


def extract_zip_safe(zip_path: Path, dest_dir: Path) -> Path:
    """Extract a local zip archive safely (rejecting path traversal) and find class root."""
    dest = Path(dest_dir).resolve()
    dest.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path) as zf:
        for info in zf.infolist():
            member_path = (dest / info.filename).resolve()
            try:
                member_path.relative_to(dest)
            except ValueError as exc:
                raise ValueError(f"unsafe zip member path: {info.filename!r}") from exc
        zf.extractall(dest)
    return find_class_root(dest)


def scan_and_clean(class_root: Path, *, exclude_augmented: bool = True) -> CleanResult:
    """Scan class folders, exclude augmented copies, and remove SHA-256 dups/conflicts."""
    root = Path(class_root)
    _validate_class_dir(root)

    classes = sorted(LABEL_MAP)
    counts_raw = {c: 0 for c in classes}
    counts_aug = {c: 0 for c in classes}
    counts_non_image = {c: 0 for c in classes}
    counts_unreadable = {c: 0 for c in classes}
    candidates: list[ImageRecord] = []

    for source_class in classes:
        true_code, proxy = LABEL_MAP[source_class]
        folder = root / source_class
        for path in sorted(folder.iterdir(), key=lambda p: p.name):
            if not path.is_file():
                continue
            if path.suffix.lower() not in IMAGE_SUFFIXES:
                counts_non_image[source_class] += 1
                continue
            counts_raw[source_class] += 1
            if exclude_augmented and is_augmented_name(path.name):
                counts_aug[source_class] += 1
                continue
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            try:
                with Image.open(io.BytesIO(raw)) as im:
                    im.load()
                    width, height = im.size
                    ah = average_hash(im)
            except (UnidentifiedImageError, OSError, ValueError):
                counts_unreadable[source_class] += 1
                continue
            candidates.append(
                ImageRecord(
                    path=path,
                    source_class=source_class,
                    true_code=true_code,
                    proxy=proxy,
                    sha256=digest,
                    ahash=ah,
                    width=width,
                    height=height,
                )
            )

    classes_by_sha: dict[str, set[str]] = defaultdict(set)
    for rec in candidates:
        classes_by_sha[rec.sha256].add(rec.source_class)
    conflict_shas = {sha for sha, seen in classes_by_sha.items() if len(seen) > 1}

    label_conflicts_by_class = {c: 0 for c in classes}
    no_conflict: list[ImageRecord] = []
    for rec in candidates:
        if rec.sha256 in conflict_shas:
            label_conflicts_by_class[rec.source_class] += 1
        else:
            no_conflict.append(rec)

    exact_dups_by_class = {c: 0 for c in classes}
    seen_sha: set[str] = set()
    originals: list[ImageRecord] = []
    for rec in sorted(no_conflict, key=lambda r: (r.source_class, r.path.name)):
        if rec.sha256 in seen_sha:
            exact_dups_by_class[rec.source_class] += 1
            continue
        seen_sha.add(rec.sha256)
        originals.append(rec)

    counts_clean = {c: 0 for c in classes}
    for rec in originals:
        counts_clean[rec.source_class] += 1

    return CleanResult(
        originals=originals,
        counts_raw=counts_raw,
        counts_augmented_removed=counts_aug,
        counts_non_image_skipped=counts_non_image,
        counts_unreadable_skipped=counts_unreadable,
        exact_duplicates_removed=sum(exact_dups_by_class.values()),
        exact_duplicates_by_class=exact_dups_by_class,
        label_conflict_hashes=len(conflict_shas),
        label_conflicts_removed=sum(label_conflicts_by_class.values()),
        label_conflicts_by_class=label_conflicts_by_class,
        counts_clean=counts_clean,
    )


def detect_near_duplicates(
    records: list[ImageRecord], *, threshold: int = DEFAULT_AHASH_THRESHOLD
) -> dict[str, dict[str, int]]:
    """Count identical (distance 0) and near-duplicate (distance <= threshold) aHash pairs."""
    stats: dict[str, dict[str, int]] = {}
    by_class: dict[str, list[ImageRecord]] = {c: [] for c in sorted(LABEL_MAP)}
    for rec in records:
        by_class.setdefault(rec.source_class, []).append(rec)

    for source_class, items in sorted(by_class.items()):
        identical_pairs = 0
        near_pairs = 0
        hash_counts: dict[int, int] = defaultdict(int)
        for rec in items:
            hash_counts[rec.ahash] += 1
        for i in range(len(items)):
            hi = items[i].ahash
            for j in range(i + 1, len(items)):
                dist = hamming_distance(hi, items[j].ahash)
                if dist == 0:
                    identical_pairs += 1
                if dist <= threshold:
                    near_pairs += 1
        stats[source_class] = {
            "identical_ahash_groups": sum(1 for c in hash_counts.values() if c > 1),
            "identical_ahash_pairs": identical_pairs,
            "near_dup_pairs": near_pairs,
        }

    cross_identical = 0
    cross_near = 0
    for i in range(len(records)):
        ci, hi = records[i].source_class, records[i].ahash
        for j in range(i + 1, len(records)):
            if records[j].source_class == ci:
                continue
            dist = hamming_distance(hi, records[j].ahash)
            if dist == 0:
                cross_identical += 1
            if dist <= threshold:
                cross_near += 1
    stats["_cross_class"] = {
        "identical_ahash_pairs": cross_identical,
        "near_dup_pairs": cross_near,
    }
    return stats


def stratified_sample(
    records: list[ImageRecord],
    *,
    per_class: int = DEFAULT_PER_CLASS,
    uveitis_per_class: int | None = None,
    seed: int = DEFAULT_SEED,
) -> list[ImageRecord]:
    """Draw a reproducible stratified random sample from cleaned original records."""
    if per_class < 1:
        raise ValueError("per_class must be at least 1")
    uveitis_n = (
        uveitis_per_class
        if uveitis_per_class is not None
        else min(DEFAULT_UVEITIS_PER_CLASS, per_class)
    )
    if uveitis_n < 1:
        raise ValueError("uveitis_per_class must be at least 1")

    rng = random.Random(seed)
    sampled: list[ImageRecord] = []
    for source_class in sorted(LABEL_MAP):
        pool = sorted(
            (r for r in records if r.source_class == source_class),
            key=lambda r: (r.path.name, r.sha256),
        )
        target = uveitis_n if source_class == "Uveitis" else per_class
        if len(pool) < target:
            raise ValueError(
                f"{source_class}: requested {target}, only {len(pool)} cleaned originals available"
            )
        picked = rng.sample(pool, target)
        sampled.extend(sorted(picked, key=lambda r: r.path.name))
    return sampled


def write_labels_csv(records: list[ImageRecord], out_csv: Path) -> Path:
    """Write ``labels.csv`` with paths relative to ``out_csv.parent`` (POSIX separators)."""
    target = Path(out_csv)
    target.parent.mkdir(parents=True, exist_ok=True)
    base_dir = target.parent.resolve()
    with target.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.writer(fh)
        writer.writerow(CSV_COLUMNS)
        for rec in records:
            rel = Path(os.path.relpath(rec.path.resolve(), base_dir)).as_posix()
            writer.writerow(
                [
                    rel,
                    rec.true_code,
                    "true" if rec.proxy else "false",
                    rec.source_class,
                    rec.sha256,
                ]
            )
    return target


def _parse_args(argv: list[str] | None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=(__doc__ or "").split("\n\n")[0])
    source = ap.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path, help="extracted local dataset directory")
    source.add_argument("--zip", type=Path, help="local Mendeley dataset zip file")
    ap.add_argument(
        "--extract-dir",
        type=Path,
        default=None,
        help="extraction directory when using --zip (default: <zip-dir>/raw)",
    )
    ap.add_argument(
        "--force-extract",
        action="store_true",
        help="re-extract --zip even if --extract-dir already exists",
    )
    ap.add_argument("--out", type=Path, required=True, help="output labels.csv path")
    ap.add_argument(
        "--per-class",
        type=int,
        default=DEFAULT_PER_CLASS,
        help=f"images per catalogue class (default: {DEFAULT_PER_CLASS})",
    )
    ap.add_argument(
        "--uveitis-per-class",
        type=int,
        default=None,
        help=f"images for Uveitis / out_of_catalogue (default: min({DEFAULT_UVEITIS_PER_CLASS}, --per-class))",
    )
    ap.add_argument(
        "--seed",
        type=int,
        default=DEFAULT_SEED,
        help=f"fixed random seed (default: {DEFAULT_SEED})",
    )
    ap.add_argument(
        "--ahash-threshold",
        type=int,
        default=DEFAULT_AHASH_THRESHOLD,
        help=f"max Hamming distance for near-duplicate report (default: {DEFAULT_AHASH_THRESHOLD})",
    )
    args = ap.parse_args(argv)
    if args.per_class < 1:
        ap.error("--per-class must be at least 1")
    if args.uveitis_per_class is not None and args.uveitis_per_class < 1:
        ap.error("--uveitis-per-class must be at least 1")
    if args.ahash_threshold < 0:
        ap.error("--ahash-threshold must be >= 0")
    return args


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    try:
        if args.zip is not None:
            if not args.zip.is_file():
                raise ValueError(f"--zip file not found: {args.zip}")
            zip_digest = sha256_file(args.zip)
            print(f"Dataset zip: {args.zip.name} ({args.zip.stat().st_size} bytes)")
            print(f"Zip SHA-256: {zip_digest}")
            dest = args.extract_dir or (args.zip.parent / "raw")
            if args.force_extract or not dest.exists() or not any(dest.iterdir()):
                class_root = extract_zip_safe(args.zip, dest)
            else:
                class_root = find_class_root(dest)
        else:
            class_root = find_class_root(args.input)

        cleaned = scan_and_clean(class_root, exclude_augmented=True)
        near = detect_near_duplicates(cleaned.originals, threshold=args.ahash_threshold)
        sample = stratified_sample(
            cleaned.originals,
            per_class=args.per_class,
            uveitis_per_class=args.uveitis_per_class,
            seed=args.seed,
        )
        out_path = write_labels_csv(sample, args.out)
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        print(f"error: {exc}")
        return 2

    sample_counts = {c: 0 for c in sorted(LABEL_MAP)}
    for rec in sample:
        sample_counts[rec.source_class] += 1

    print(f"Dataset DOI: {DATASET_DOI} | Licence: {DATASET_LICENCE}")
    print("Note: no patient_id exists in this dataset; no patient-level split is possible.")
    print(f"Seed: {args.seed} | Near-duplicate aHash threshold: <= {args.ahash_threshold}")
    print("Per-class audit:")
    for cls in sorted(LABEL_MAP):
        code, proxy = LABEL_MAP[cls]
        label = f"{code} (proxy)" if proxy else code
        nd = near[cls]
        print(
            f"  {cls:15s} -> {label:16s} | raw={cleaned.counts_raw[cls]:3d} "
            f"aug_removed={cleaned.counts_augmented_removed[cls]:3d} "
            f"sha_dup={cleaned.exact_duplicates_by_class[cls]:2d} "
            f"conflict={cleaned.label_conflicts_by_class[cls]:2d} "
            f"unreadable={cleaned.counts_unreadable_skipped[cls]:2d} "
            f"clean={cleaned.counts_clean[cls]:3d} "
            f"ahash_d0_groups={nd['identical_ahash_groups']:2d} "
            f"ahash_near_pairs={nd['near_dup_pairs']:3d} "
            f"sampled={sample_counts[cls]:3d}"
        )
    cross = near["_cross_class"]
    print(
        f"Totals: raw={sum(cleaned.counts_raw.values())}, "
        f"aug_removed={sum(cleaned.counts_augmented_removed.values())}, "
        f"exact_dups_removed={cleaned.exact_duplicates_removed}, "
        f"label_conflict_hashes={cleaned.label_conflict_hashes} "
        f"(files_removed={cleaned.label_conflicts_removed}), "
        f"clean_originals={len(cleaned.originals)}, "
        f"cross_class_ahash_d0={cross['identical_ahash_pairs']}, "
        f"cross_class_ahash_near={cross['near_dup_pairs']}, "
        f"sampled={len(sample)}"
    )
    print(f"Wrote: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Validate and prepare a clinician-reviewed external-eye image manifest.

Expected manifest columns:
    image_id, label, patient_id, capture_type, expert_agreement

Labels use the exact external-eye catalogue order in LABELS below.
Images are read from <data>/images/<image_id>.* and the validated manifest
is written to <data>/manifest.csv. Patient-group splitting is validated
later by the training script.
"""

from __future__ import annotations

import argparse
import csv
from pathlib import Path

import cv2
import pandas as pd

LABELS = (
    "normal",
    "conjunctivitis",
    "blepharitis",
    "scleral_icterus",
    "eyelid_disorder",
    "chalazion",
    "hordeolum",
    "entropion",
    "ectropion",
    "cataract",
    "pterygium",
    "pinguecula",
    "subconjunctival_hemorrhage",
    "corneal_opacity",
    "microphthalmia",
    "glaucoma_signs",
    "coloboma",
    "ptosis",
    "anisocoria",
    "strabismus",
    "nystagmus",
)
REQUIRED = {"image_id", "label", "patient_id", "capture_type", "expert_agreement"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    args = parser.parse_args()

    df = pd.read_csv(args.manifest)
    missing = REQUIRED - set(df.columns)
    if missing:
        raise SystemExit(f"Missing manifest columns: {sorted(missing)}")

    df["label"] = df["label"].astype(str).str.strip()
    unknown = sorted(set(df["label"]) - set(LABELS))
    if unknown:
        raise SystemExit(f"Unknown labels: {unknown}")

    bad_agreement = df.loc[
        ~df["expert_agreement"].astype(str).str.lower().isin({"yes", "reviewed", "agreed"}),
        "image_id",
    ].tolist()
    if bad_agreement:
        raise SystemExit(
            "Every image needs expert_agreement=yes/reviewed/agreed. "
            f"Missing for: {bad_agreement[:20]}"
        )

    kept: list[dict] = []
    image_dir = args.data / "images"
    for row in df.to_dict("records"):
        image_id = str(row["image_id"]).strip()
        matches = sorted(
            p for p in image_dir.iterdir()
            if p.is_file() and p.stem == image_id
        ) if image_dir.is_dir() else []
        if not matches:
            print(f"Skipping missing image: {image_id}")
            continue
        image = cv2.imread(str(matches[0]), cv2.IMREAD_COLOR)
        if image is None:
            print(f"Skipping unreadable image: {image_id}")
            continue
        height, width = image.shape[:2]
        if height < 224 or width < 224:
            print(f"Skipping small image: {image_id} ({width}x{height})")
            continue
        row["label"] = str(LABELS.index(str(row["label"])))
        kept.append(row)

    if not kept:
        raise SystemExit("No validated images remain")

    out = args.data / "manifest.csv"
    args.data.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(kept[0]))
        writer.writeheader()
        writer.writerows(kept)

    prepared = pd.read_csv(out)
    counts = prepared.groupby("label").size().to_dict()
    print(f"Prepared {len(prepared)} images")
    print("Label counts:", counts)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()

"""Train and export a clinician-reviewed external-eye ONNX model.

This script intentionally does not accept synthetic/mock images as a
replacement for reviewed clinical data. Supply a prepared manifest.csv
with images grouped by patient_id.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import timm
import torch
import torch.nn.functional as F
from sklearn.metrics import balanced_accuracy_score, confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold
from torch.utils.data import DataLoader, Dataset
from torchvision.transforms import v2

SIZE = 224
CLASSES = (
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
MEAN = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
STD = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)


def seed_all(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    torch.cuda.manual_seed_all(seed)


def load_images(df: pd.DataFrame, image_dir: Path) -> np.ndarray:
    out = np.empty((len(df), SIZE, SIZE, 3), dtype=np.uint8)
    for i, image_id in enumerate(df["image_id"].astype(str)):
        matches = list(image_dir.glob(f"{image_id}.*"))
        if not matches:
            raise SystemExit(f"Missing image: {image_id}")
        bgr = cv2.imread(str(matches[0]), cv2.IMREAD_COLOR)
        if bgr is None:
            raise SystemExit(f"Unreadable image: {image_id}")
        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        out[i] = cv2.resize(rgb, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
    return out


class ExternalEyeDataset(Dataset):
    def __init__(self, x: np.ndarray, y: np.ndarray, train: bool) -> None:
        self.x, self.y = x, y
        self.transform = v2.Compose([
            v2.RandomHorizontalFlip(),
            v2.RandomAffine(degrees=8, scale=(0.92, 1.08), translate=(0.03, 0.03)),
            v2.ColorJitter(brightness=0.18, contrast=0.18, saturation=0.12, hue=0.02),
            v2.RandomApply([v2.GaussianBlur(5, sigma=(0.1, 1.0))], p=0.15),
        ]) if train else None

    def __len__(self) -> int:
        return len(self.y)

    def __getitem__(self, index: int) -> tuple[torch.Tensor, int]:
        image = torch.from_numpy(self.x[index]).permute(2, 0, 1)
        if self.transform:
            image = self.transform(image)
        return image, int(self.y[index])


def normalize(batch: torch.Tensor, device: str) -> torch.Tensor:
    x = batch.to(device, non_blocking=True).float() / 255.0
    return (x - MEAN.to(device)) / STD.to(device)


@torch.no_grad()
def predict(model: torch.nn.Module, x: np.ndarray, device: str) -> np.ndarray:
    model.eval()
    out = []
    for start in range(0, len(x), 64):
        batch = torch.from_numpy(x[start:start + 64]).permute(0, 3, 1, 2)
        batch = normalize(batch, device)
        out.append(model(batch).float().softmax(1).cpu().numpy())
    return np.concatenate(out)


def metrics(probs: np.ndarray, y: np.ndarray) -> dict:
    if len(y) == 0:
        return {"n": 0}
    pred = probs.argmax(1)
    cm = confusion_matrix(y, pred, labels=list(range(len(CLASSES))))
    recall = {
        cls: float(cm[i, i] / cm[i].sum()) if cm[i].sum() else None
        for i, cls in enumerate(CLASSES)
    }
    return {
        "n": len(y),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
        "per_class_recall": recall,
        "confusion_matrix": cm.tolist(),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--epochs", type=int, default=30)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    seed_all(args.seed)

    df = pd.read_csv(args.data / "manifest.csv")
    y_all = df["label"].to_numpy(np.int64)
    if set(y_all) != set(range(len(CLASSES))):
        raise SystemExit("Manifest must contain at least one sample for every external-eye class")

    groups = df["patient_id"].fillna("").astype(str).to_numpy()
    if len(set(groups)) < 7:
        raise SystemExit("At least 7 patient groups are required for a safe grouped split")

    x_all = load_images(df, args.data / "images")
    sgkf = StratifiedGroupKFold(n_splits=7, shuffle=True, random_state=args.seed)
    folds = [test for _, test in sgkf.split(x_all, y_all, groups)]
    test_idx, val_idx = folds[0], folds[1]
    train_idx = np.setdiff1d(np.arange(len(y_all)), np.concatenate([test_idx, val_idx]))
    if len(set(y_all[test_idx])) != len(CLASSES) or len(set(y_all[val_idx])) != len(CLASSES):
        raise SystemExit("Val/test split is missing one or more classes")

    device = "cuda" if torch.cuda.is_available() else "cpu"
    train = DataLoader(
        ExternalEyeDataset(x_all[train_idx], y_all[train_idx], True),
        batch_size=args.batch,
        shuffle=True,
        num_workers=0,
        drop_last=True,
    )
    model = timm.create_model("efficientnet_b0", pretrained=True, num_classes=len(CLASSES)).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    scheduler = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=args.lr, total_steps=args.epochs * len(train), pct_start=0.1
    )

    counts = np.bincount(y_all[train_idx], minlength=len(CLASSES)).astype(np.float64)
    weights = torch.tensor((counts.sum() / counts) ** 0.5, dtype=torch.float32, device=device)
    weights = weights / weights.mean()

    args.out.mkdir(parents=True, exist_ok=True)
    checkpoint = args.out / "external_eye_best.pt"
    best_score = -1.0
    for epoch in range(1, args.epochs + 1):
        model.train()
        for images, labels in train:
            images = normalize(images, device)
            loss = F.cross_entropy(model(images), labels.to(device), weight=weights, label_smoothing=0.05)
            optimizer.zero_grad(set_to_none=True)
            loss.backward()
            optimizer.step()
            scheduler.step()
        val_probs = predict(model, x_all[val_idx], device)
        val_metrics = metrics(val_probs, y_all[val_idx])
        score = val_metrics["balanced_accuracy"]
        print(f"epoch={epoch} val_balanced_accuracy={score:.4f}")
        if score > best_score:
            best_score = score
            torch.save({k: v.detach().cpu() for k, v in model.state_dict().items()}, checkpoint)

    model.load_state_dict(torch.load(checkpoint, map_location=device, weights_only=True))
    val_probs = predict(model, x_all[val_idx], device)
    test_probs = predict(model, x_all[test_idx], device)
    result = {
        "arch": "efficientnet_b0",
        "classes": list(CLASSES),
        "input_size": SIZE,
        "counts": {
            "train": len(train_idx),
            "val": len(val_idx),
            "test": len(test_idx),
        },
        "val": metrics(val_probs, y_all[val_idx]),
        "test": metrics(test_probs, y_all[test_idx]),
    }

    model = model.float().cpu().eval()
    onnx_path = args.out / "external_eye.onnx"
    torch.onnx.export(
        model,
        torch.randn(1, 3, SIZE, SIZE),
        onnx_path,
        input_names=["input"],
        output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
    )
    result["sha256"] = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
    (args.out / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()

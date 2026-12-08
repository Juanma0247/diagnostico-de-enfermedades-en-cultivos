"""Out-of-domain evaluation on PlantDoc field photos (experiment E5), shared classes only.

Usage:
  python -m src.plantdoc --download
  python -m src.plantdoc --checkpoint models/checkpoints/e1_mnv3_ce/best.pt
"""
import argparse
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd
from torch.utils.data import DataLoader

from .config import DATA_DIR, REPORTS_DIR
from .data import IMAGE_EXTENSIONS, LeafDataset
from .evaluate import predict_loader
from .metrics import compute_metrics
from .models import load_checkpoint
from .utils import experiment_name, get_device, log, save_json

PLANTDOC_REPO = "https://github.com/pratikkayal/PlantDoc-Dataset.git"
PLANTDOC_DIR = DATA_DIR / "plantdoc"

TO_PLANTVILLAGE = {
  "Apple Scab Leaf": "Apple___Apple_scab",
  "Apple leaf": "Apple___healthy",
  "Apple rust leaf": "Apple___Cedar_apple_rust",
  "Bell_pepper leaf": "Pepper,_bell___healthy",
  "Bell_pepper leaf spot": "Pepper,_bell___Bacterial_spot",
  "Blueberry leaf": "Blueberry___healthy",
  "Cherry leaf": "Cherry_(including_sour)___healthy",
  "Corn Gray leaf spot": "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
  "Corn leaf blight": "Corn_(maize)___Northern_Leaf_Blight",
  "Corn rust leaf": "Corn_(maize)___Common_rust_",
  "Peach leaf": "Peach___healthy",
  "Potato leaf early blight": "Potato___Early_blight",
  "Potato leaf late blight": "Potato___Late_blight",
  "Raspberry leaf": "Raspberry___healthy",
  "Soyabean leaf": "Soybean___healthy",
  "Squash Powdery mildew leaf": "Squash___Powdery_mildew",
  "Strawberry leaf": "Strawberry___healthy",
  "Tomato Early blight leaf": "Tomato___Early_blight",
  "Tomato Septoria leaf spot": "Tomato___Septoria_leaf_spot",
  "Tomato leaf": "Tomato___healthy",
  "Tomato leaf bacterial spot": "Tomato___Bacterial_spot",
  "Tomato leaf late blight": "Tomato___Late_blight",
  "Tomato leaf mosaic virus": "Tomato___Tomato_mosaic_virus",
  "Tomato leaf yellow virus": "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
  "Tomato mold leaf": "Tomato___Leaf_Mold",
  "Tomato two spotted spider mites leaf": "Tomato___Spider_mites Two-spotted_spider_mite",
  "grape leaf": "Grape___healthy",
  "grape leaf black rot": "Grape___Black_rot",
}


def download():
  if not PLANTDOC_DIR.exists():
    subprocess.run(["git", "clone", "--depth", "1", PLANTDOC_REPO, str(PLANTDOC_DIR)], check=True)
  log(f"PlantDoc in {PLANTDOC_DIR}")


def build_frame(class_names, split="test"):
  index = {c: i for i, c in enumerate(class_names)}
  rows, skipped = [], set()
  for class_dir in sorted((PLANTDOC_DIR / split).iterdir()):
    target = TO_PLANTVILLAGE.get(class_dir.name)
    if target is None or target not in index:
      skipped.add(class_dir.name)
      continue
    for img in class_dir.iterdir():
      if img.suffix.lower() in IMAGE_EXTENSIONS:
        rows.append({"path": f"{class_dir.name}/{img.name}", "label": index[target], "class_name": target})
  if skipped:
    log("PlantDoc folders without a PlantVillage match:", sorted(skipped))
  return pd.DataFrame(rows)


def evaluate(checkpoint, split="test"):
  device = get_device()
  model, ckpt = load_checkpoint(checkpoint, device)
  names = ckpt["class_names"]
  df = build_frame(names, split)
  y, probs = predict_loader(model, DataLoader(LeafDataset(df, PLANTDOC_DIR / split), batch_size=64), device)
  shared = sorted(df["label"].unique())
  restricted = np.full_like(probs, 0.0)
  restricted[:, shared] = probs[:, shared]
  metrics = {
    "all_38_classes": compute_metrics(y, probs, len(names)),
    "restricted_to_shared": compute_metrics(y, restricted / restricted.sum(1, keepdims=True), len(names)),
    "images": int(len(df)), "shared_classes": len(shared), "checkpoint": str(checkpoint),
  }
  out = REPORTS_DIR / "metrics" / experiment_name(checkpoint) / "plantdoc_metrics.json"
  save_json(metrics, out)
  log(f"PlantDoc ({len(df)} images, {len(shared)} classes): "
      f"F1 {metrics['all_38_classes']['f1_macro']:.4f} | acc {metrics['all_38_classes']['accuracy']:.4f}")
  return metrics


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--download", action="store_true")
  p.add_argument("--checkpoint")
  a = p.parse_args()
  if a.download:
    download()
  if a.checkpoint:
    evaluate(a.checkpoint)

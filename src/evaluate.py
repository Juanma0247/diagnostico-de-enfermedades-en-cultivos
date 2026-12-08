"""Test-set report (deliverable c): metrics, per-class report, confusion matrix, worst confusions.

Usage:
  python -m src.evaluate --checkpoint models/checkpoints/e1_mnv3_ce/best.pt
  python -m src.evaluate --checkpoint ... --split valid
  python -m src.evaluate --checkpoint models/release/e1_mnv3_ce.pt --segmented   (E4 without retraining)
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from sklearn.metrics import classification_report, confusion_matrix
from torch.utils.data import DataLoader
from tqdm.auto import tqdm

from .config import COLOR_DIR, REPORTS_DIR, SEGMENTED_DIR
from .data import LeafDataset, load_split, to_segmented
from .metrics import compute_metrics
from .models import load_checkpoint
from .plots import plot_confusion
from .utils import experiment_name, get_device, log, save_json


@torch.no_grad()
def predict_loader(model, loader, device):
  probs, labels = [], []
  for x, y in tqdm(loader, desc="predict", leave=False):
    probs.append(torch.softmax(model(x.to(device)), 1).cpu().numpy())
    labels.append(y.numpy())
  return np.concatenate(labels), np.concatenate(probs)


def evaluate(checkpoint, split="test", batch_size=128, workers=2, root=COLOR_DIR, out_dir=None, segmented=False):
  device = get_device()
  model, ckpt = load_checkpoint(checkpoint, device)
  class_names = ckpt["class_names"]
  n = len(class_names)
  df = load_split(split)
  if segmented:
    root = SEGMENTED_DIR
    df = to_segmented(df)
  loader = DataLoader(LeafDataset(df, root), batch_size=batch_size, num_workers=workers)
  y, probs = predict_loader(model, loader, device)
  pred = probs.argmax(1)

  out_dir = Path(out_dir or REPORTS_DIR / "metrics" / experiment_name(checkpoint) / ("segmented" if segmented else ""))
  metrics = compute_metrics(y, probs, n)
  metrics.update({"split": split, "segmented": segmented, "images": int(len(y)), "checkpoint": str(checkpoint), "arch": ckpt["arch"]})
  save_json(metrics, out_dir / f"{split}_metrics.json")

  report = classification_report(y, pred, labels=range(n), target_names=class_names, output_dict=True, zero_division=0)
  pd.DataFrame(report).T.to_csv(out_dir / f"{split}_per_class.csv")
  cm = confusion_matrix(y, pred, labels=range(n))
  pd.DataFrame(cm, index=class_names, columns=class_names).to_csv(out_dir / f"{split}_confusion.csv")
  plot_confusion(cm, class_names, out_dir / f"{split}_confusion.png")

  off = cm.copy()
  np.fill_diagonal(off, 0)
  pairs = [(class_names[i], class_names[j], int(off[i, j])) for i, j in zip(*np.nonzero(off))]
  pairs.sort(key=lambda t: -t[2])
  pd.DataFrame(pairs, columns=["real", "predicted", "count"]).to_csv(out_dir / f"{split}_top_confusions.csv", index=False)
  errors = df.assign(pred=[class_names[p] for p in pred], confidence=probs.max(1))[pred != y]
  errors.to_csv(out_dir / f"{split}_errors.csv", index=False)

  log(f"{split}: acc {metrics['accuracy']:.4f} | F1-macro {metrics['f1_macro']:.4f} | "
      f"macro acc {metrics['macro_avg_accuracy']:.4f} | top-3 {metrics['top3_accuracy']:.4f}")
  log(f"reports in {out_dir}")
  return metrics


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--checkpoint", required=True)
  p.add_argument("--split", default="test", choices=["train", "valid", "test"])
  p.add_argument("--batch-size", type=int, default=128)
  p.add_argument("--workers", type=int, default=2)
  p.add_argument("--segmented", action="store_true", help="evaluate on raw/segmented (background removed)")
  a = p.parse_args()
  evaluate(a.checkpoint, a.split, a.batch_size, a.workers, segmented=a.segmented)

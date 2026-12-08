"""Splits, dataset and transforms shared by training, evaluation, Space and app.

Normalization with ImageNet mean/std lives inside the model (see models.py), so every
consumer only has to feed RGB values in [0, 1] resized to 256 and center-cropped to 224.

Usage:
  python -m src.data --make-splits   # writes splits/{train,valid,test}.csv and labels/classes.json
"""
import argparse
import re
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.model_selection import StratifiedGroupKFold
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms as T

from .config import (COLOR_DIR, IMG_SIZE, LABELS_PATH, RESIZE_SIZE, SEED, SEGMENTED_DIR,
                     SPLITS_DIR, SPLIT_FRACTIONS)
from .utils import load_json, log, save_json

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png"}
AUGMENT_SUFFIX = re.compile(r"(_?(new)?\d*deg\w*|_?flip\w*|_?change_?\d+|_?copy|\s*\(\d+\))$", re.IGNORECASE)


def leaf_group(filename: str) -> str:
  """PlantVillage stores several photos/augmentations of the same leaf. The text after '___'
  identifies the source leaf, so all its variants must land in the same split."""
  stem = Path(filename).stem
  key = stem.split("___", 1)[1] if "___" in stem else stem
  previous = None
  while previous != key:
    previous = key
    key = AUGMENT_SUFFIX.sub("", key).strip()
  return key.lower()


def list_images(root: Path) -> pd.DataFrame:
  rows = []
  for class_dir in sorted(p for p in root.iterdir() if p.is_dir()):
    for img in sorted(class_dir.iterdir()):
      if img.suffix.lower() in IMAGE_EXTENSIONS:
        rows.append({"path": f"{class_dir.name}/{img.name}", "class_name": class_dir.name})
  return pd.DataFrame(rows)


def make_splits(root: Path = COLOR_DIR, out_dir: Path = SPLITS_DIR, seed: int = SEED):
  df = list_images(root)
  classes = sorted(df["class_name"].unique())
  df["label"] = df["class_name"].map({c: i for i, c in enumerate(classes)})
  df["group"] = df["class_name"] + "/" + df["path"].map(leaf_group)

  n_folds = 20
  test_folds = round(SPLIT_FRACTIONS["test"] * n_folds)
  valid_folds = round(SPLIT_FRACTIONS["valid"] * n_folds)
  sgkf = StratifiedGroupKFold(n_splits=n_folds, shuffle=True, random_state=seed)
  fold = np.zeros(len(df), dtype=int)
  for k, (_, idx) in enumerate(sgkf.split(df, df["label"], df["group"])):
    fold[idx] = k
  df["split"] = np.where(fold < test_folds, "test", np.where(fold < test_folds + valid_folds, "valid", "train"))

  out_dir.mkdir(parents=True, exist_ok=True)
  for split in ("train", "valid", "test"):
    part = df[df["split"] == split][["path", "label", "class_name", "group"]]
    part.to_csv(out_dir / f"{split}.csv", index=False)
    log(f"{split}: {len(part)} images, {part['group'].nunique()} leaves")
  leaked = set(df[df.split == "train"].group) & set(df[df.split == "test"].group)
  log(f"groups shared between train and test: {len(leaked)}")
  update_labels(classes)
  return df


def update_labels(classes):
  """Keep labels/classes.json (Spanish names, advice) aligned with the class order."""
  labels = load_json(LABELS_PATH) if LABELS_PATH.exists() else {"classes": []}
  known = {c["id"]: c for c in labels["classes"]}
  labels["classes"] = [{**known.get(c, {"id": c}), "index": i} for i, c in enumerate(classes)]
  missing = [c for c in classes if c not in known]
  if missing:
    log("classes without Spanish metadata in labels/classes.json:", missing)
  save_json(labels, LABELS_PATH)


def load_split(split: str, splits_dir: Path = SPLITS_DIR) -> pd.DataFrame:
  return pd.read_csv(splits_dir / f"{split}.csv")


def load_class_names():
  return [c["id"] for c in sorted(load_json(LABELS_PATH)["classes"], key=lambda c: c["index"])]


def class_counts(df: pd.DataFrame, num_classes: int) -> torch.Tensor:
  counts = Counter(df["label"])
  return torch.tensor([counts.get(i, 0) for i in range(num_classes)], dtype=torch.float)


def eval_transform():
  return T.Compose([T.Resize(RESIZE_SIZE), T.CenterCrop(IMG_SIZE), T.ToTensor()])


def train_transform():
  return T.Compose([
    T.RandomResizedCrop(IMG_SIZE, scale=(0.6, 1.0)),
    T.RandomHorizontalFlip(),
    T.RandomVerticalFlip(),
    T.RandomRotation(25),
    T.ColorJitter(brightness=0.3, contrast=0.3, saturation=0.3, hue=0.05),
    T.RandomApply([T.GaussianBlur(5, sigma=(0.1, 2.0))], p=0.2),
    T.ToTensor(),
  ])


class LeafDataset(Dataset):
  def __init__(self, df: pd.DataFrame, root: Path = COLOR_DIR, transform=None):
    self.paths = df["path"].tolist()
    self.labels = df["label"].tolist()
    self.root = Path(root)
    self.transform = transform or eval_transform()

  def __len__(self):
    return len(self.paths)

  def __getitem__(self, i):
    img = Image.open(self.root / self.paths[i]).convert("RGB")
    return self.transform(img), self.labels[i]


def segmented_path(path: str) -> str:
  """raw/segmented uses the same folders but files end in '_final_masked.jpg'."""
  p = Path(path)
  return f"{p.parent}/{p.stem}_final_masked.jpg"


def to_segmented(df: pd.DataFrame) -> pd.DataFrame:
  """Point a split to raw/segmented. Some segmented files carry a '<uuid>___' prefix the color file lacks
  (all of Corn Common_rust); 4 images have no segmented version and are dropped."""
  files, aliases = set(), {}
  for class_dir in SEGMENTED_DIR.iterdir():
    for f in class_dir.iterdir():
      rel = f"{class_dir.name}/{f.name}"
      files.add(rel)
      if "___" in f.name:
        aliases[f"{class_dir.name}/{f.name.split('___', 1)[1]}"] = rel

  def resolve(path):
    seg = segmented_path(path)
    return seg if seg in files else aliases.get(seg)

  out = df.assign(path=df["path"].map(resolve))
  missing = int(out["path"].isna().sum())
  if missing:
    log(f"{missing} images without a segmented version were dropped")
  return out.dropna(subset=["path"]).reset_index(drop=True)


def build_loaders(batch_size=64, num_workers=2, root=COLOR_DIR, subset=None, segmented=False):
  dfs = {s: load_split(s) for s in ("train", "valid", "test")}
  if segmented:
    root = SEGMENTED_DIR
    dfs = {s: to_segmented(d) for s, d in dfs.items()}
  if subset:
    dfs = {s: d.groupby("label", group_keys=False).apply(lambda g: g.head(max(1, subset // 38))) for s, d in dfs.items()}
  pin = torch.cuda.is_available()
  loaders = {
    "train": DataLoader(LeafDataset(dfs["train"], root, train_transform()), batch_size=batch_size,
                        shuffle=True, num_workers=num_workers, pin_memory=pin, drop_last=True,
                        persistent_workers=num_workers > 0),
    "valid": DataLoader(LeafDataset(dfs["valid"], root), batch_size=batch_size, num_workers=num_workers,
                        pin_memory=pin, persistent_workers=num_workers > 0),
    "test": DataLoader(LeafDataset(dfs["test"], root), batch_size=batch_size, num_workers=num_workers,
                       pin_memory=pin),
  }
  return loaders, dfs


if __name__ == "__main__":
  parser = argparse.ArgumentParser()
  parser.add_argument("--make-splits", action="store_true")
  args = parser.parse_args()
  if args.make_splits:
    make_splits()

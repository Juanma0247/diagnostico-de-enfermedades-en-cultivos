"""Exploratory analysis of the splits: class balance, image sizes, sample grid.

Usage:
  python -m src.eda
"""
import pandas as pd
from PIL import Image

from .config import COLOR_DIR, REPORTS_DIR
from .data import load_split
from .plots import plot_class_distribution, plot_samples
from .utils import log, save_json


def sample_items(df):
  """First image of each class (alphabetical by class id), as (image, class id) pairs for plot_samples."""
  first = df.groupby("class_name")["path"].first().sort_index()
  return [(Image.open(COLOR_DIR / path), name) for name, path in first.items()]


def main(out_dir=REPORTS_DIR / "eda"):
  df = pd.concat([load_split(s).assign(split=s) for s in ("train", "valid", "test")])
  plot_class_distribution(df, out_dir / "class_distribution.png")
  counts = df.groupby("class_name").size().sort_values()
  table = df.groupby(["class_name", "split"]).size().unstack(fill_value=0)[["train", "valid", "test"]]
  table["total"] = table.sum(1)
  table.sort_values("total").to_csv(out_dir / "class_counts.csv")

  sizes = pd.Series([Image.open(COLOR_DIR / p).size for p in df["path"].sample(500, random_state=0)]).value_counts()
  summary = {
    "images": int(len(df)),
    "classes": int(df["class_name"].nunique()),
    "crops": int(df["class_name"].str.split("___").str[0].nunique()),
    "leaves": int(df["group"].nunique()),
    "per_split": df["split"].value_counts().to_dict(),
    "smallest_class": [counts.index[0], int(counts.iloc[0])],
    "largest_class": [counts.index[-1], int(counts.iloc[-1])],
    "imbalance_ratio": float(counts.iloc[-1] / counts.iloc[0]),
    "image_sizes_sample": {f"{w}x{h}": int(n) for (w, h), n in sizes.items()},
  }
  save_json(summary, out_dir / "summary.json")

  plot_samples(sample_items(df), out_dir / "samples.png")
  log(summary)
  log(f"figures in {out_dir}")


if __name__ == "__main__":
  main()

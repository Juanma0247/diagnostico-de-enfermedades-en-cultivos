"""Exploratory analysis of the splits: class balance, image sizes, sample grid.

Usage:
  python -m src.eda
"""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image

from .config import COLOR_DIR, REPORTS_DIR
from .data import load_split
from .plots import plot_class_distribution
from .utils import log, save_json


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

  classes = sorted(df["class_name"].unique())
  cols = 8
  rows = (len(classes) + cols - 1) // cols
  fig, axes = plt.subplots(rows, cols, figsize=(cols * 2, rows * 2.2))
  for ax in axes.flat:
    ax.axis("off")
  for ax, c in zip(axes.flat, classes):
    path = df[df["class_name"] == c]["path"].iloc[0]
    ax.imshow(Image.open(COLOR_DIR / path))
    ax.set_title(c.replace("___", "\n").replace("_", " ")[:40], fontsize=6)
  fig.tight_layout()
  fig.savefig(out_dir / "samples.png", dpi=150)
  plt.close(fig)
  log(summary)
  log(f"figures in {out_dir}")


if __name__ == "__main__":
  main()

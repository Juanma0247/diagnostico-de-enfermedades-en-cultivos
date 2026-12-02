"""Classical leaf segmentation (classes 3 and 4): HSV + Otsu + morphology, for experiment E4.

Mask = Otsu on (saturation weighted by "not background"), cleaned with opening/closing and
reduced to the largest connected component. The output keeps the leaf on a black background,
like PlantVillage's official segmented version.

Usage:
  python -m src.segment --demo 12               # figure comparing ours vs official
  python -m src.segment --all --out data/hsv_segmented
"""
import argparse
from pathlib import Path

import cv2
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from tqdm.auto import tqdm

from .config import COLOR_DIR, DATA_DIR, REPORTS_DIR, SEGMENTED_DIR
from .data import load_split, segmented_path
from .utils import log


def leaf_mask(bgr: np.ndarray, kernel: int = 7) -> np.ndarray:
  hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
  sat = cv2.GaussianBlur(hsv[:, :, 1], (5, 5), 0)
  _, mask = cv2.threshold(sat, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
  k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel, kernel))
  mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, k)
  mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, k, iterations=2)
  n, labels, stats, _ = cv2.connectedComponentsWithStats(mask)
  if n > 1:
    largest = 1 + np.argmax(stats[1:, cv2.CC_STAT_AREA])
    mask = np.where(labels == largest, 255, 0).astype(np.uint8)
  contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
  filled = np.zeros_like(mask)
  cv2.drawContours(filled, contours, -1, 255, cv2.FILLED)
  return filled


def segment(bgr: np.ndarray) -> np.ndarray:
  return cv2.bitwise_and(bgr, bgr, mask=leaf_mask(bgr))


def demo(n: int, out=REPORTS_DIR / "eda" / "segmentation_demo.png"):
  df = load_split("train").groupby("label").head(1).sample(n, random_state=0)
  fig, axes = plt.subplots(n, 3, figsize=(7, 2.3 * n))
  for row, path in zip(axes, df["path"]):
    bgr = cv2.imread(str(COLOR_DIR / path))
    official = cv2.imread(str(SEGMENTED_DIR / segmented_path(path)))
    panels = [bgr, segment(bgr), official if official is not None else np.zeros_like(bgr)]
    for ax, img, title in zip(row, panels, ["Original", "HSV + Otsu + morfología", "Segmentada oficial"]):
      ax.imshow(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
      ax.set_title(title, fontsize=8)
      ax.axis("off")
  fig.tight_layout()
  Path(out).parent.mkdir(parents=True, exist_ok=True)
  fig.savefig(out, dpi=130)
  plt.close(fig)
  log(f"saved {out}")


def segment_all(out_dir: Path):
  for split in ("train", "valid", "test"):
    for path in tqdm(load_split(split)["path"], desc=split):
      target = out_dir / path
      if target.exists():
        continue
      target.parent.mkdir(parents=True, exist_ok=True)
      cv2.imwrite(str(target), segment(cv2.imread(str(COLOR_DIR / path))))
  log(f"segmented images in {out_dir}")


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--demo", type=int, default=0)
  p.add_argument("--all", action="store_true")
  p.add_argument("--out", default=str(DATA_DIR / "hsv_segmented"))
  a = p.parse_args()
  if a.demo:
    demo(a.demo)
  if a.all:
    segment_all(Path(a.out))

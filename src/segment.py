"""Classical leaf segmentation (classes 3 and 4): HSV + Otsu + morphology, for experiment E4.

Mask = Otsu on (saturation weighted by "not background"), cleaned with opening/closing and
reduced to the largest connected component. The output keeps the leaf on a black background,
like PlantVillage's official segmented version.

Usage:
  python -m src.segment --demo 12               # figure comparing ours vs official
  python -m src.segment --eval 2                # IoU vs official, 2 images per class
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
  """Leaf foreground vs the gray PlantVillage background.

  Otsu on saturation alone drops dry/pale lesions and chlorotic leaves (low saturation), which
  are exactly the diseased regions we must keep. We union three cues before cleaning up:
    - Otsu on saturation (leaf is usually more saturated than the neutral gray background),
    - excess green (ExG = 2g-r-b on normalized RGB) to recover plain green leaves,
    - a warm-hue mask (yellow/brown with some saturation) to recover dry lesions.
  Then opening/closing, largest connected component and contour fill, as before."""
  hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
  h, s, v = hsv[:, :, 0], hsv[:, :, 1], hsv[:, :, 2]

  sat = cv2.GaussianBlur(s, (5, 5), 0)
  _, m_sat = cv2.threshold(sat, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

  b, g, r = (bgr[:, :, i].astype(np.float32) for i in range(3))
  total = b + g + r + 1e-6
  exg = 2 * g / total - r / total - b / total
  m_exg = ((exg > 0.02) * 255).astype(np.uint8)

  m_warm = ((((h < 45) | (h > 150)) & (s > 35) & (v > 40)) * 255).astype(np.uint8)

  mask = cv2.bitwise_or(cv2.bitwise_or(m_sat, m_exg), m_warm)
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


def evaluate(n_per_class: int = 2):
  """IoU and leaf-recall of our mask vs the official segmented dataset, over a stratified sample."""
  df = load_split("train").groupby("label", group_keys=False).head(n_per_class)
  ious, recalls, missing = [], [], 0
  for path in tqdm(df["path"], desc="iou vs official"):
    bgr = cv2.imread(str(COLOR_DIR / path))
    official = cv2.imread(str(SEGMENTED_DIR / segmented_path(path)))
    if bgr is None or official is None:
      missing += 1
      continue
    ours = leaf_mask(bgr) > 0
    off = official.sum(2) > 10
    inter = int((ours & off).sum())
    union = int((ours | off).sum())
    ious.append(inter / union if union else 1.0)
    recalls.append(inter / int(off.sum()) if off.sum() else 1.0)
  ious, recalls = np.array(ious), np.array(recalls)
  log(f"{len(ious)} images ({missing} without official): "
      f"IoU {ious.mean():.3f}, leaf recall {recalls.mean():.3f}, "
      f"IoU<0.8 in {100 * (ious < 0.8).mean():.0f}%")
  return ious, recalls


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
  p.add_argument("--eval", type=int, default=0, metavar="N_PER_CLASS",
                 help="measure IoU vs the official segmented dataset on N images per class")
  p.add_argument("--all", action="store_true")
  p.add_argument("--out", default=str(DATA_DIR / "hsv_segmented"))
  a = p.parse_args()
  if a.demo:
    demo(a.demo)
  if a.eval:
    evaluate(a.eval)
  if a.all:
    segment_all(Path(a.out))

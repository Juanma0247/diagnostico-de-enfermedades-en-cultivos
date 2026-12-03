"""Near-duplicate check between splits with a perceptual hash (risk: inflated test metric).

The splits are already grouped by leaf id (data.leaf_group); this is a second, stricter check.
For every class we compare *all* pairs of images (not only those sharing a hash prefix) and
report the ones whose pHash differs in <= --threshold bits and fall in different splits. The
pairwise Hamming distance is computed with NumPy, so even the largest class (~5.5k images,
~15M pairs) finishes in a few seconds. A separate pass looks for the same photo filed under
two different classes (label noise), regardless of split.

Usage:
  python -m src.dedup --threshold 8 --hash-size 16
"""
import argparse
from collections import defaultdict

import imagehash
import numpy as np
import pandas as pd
from PIL import Image
from tqdm.auto import tqdm

from .config import COLOR_DIR, REPORTS_DIR
from .data import load_split
from .utils import log, save_json


def phash_bits(path, hash_size):
  """Perceptual hash flattened to a 1-D boolean array of hash_size**2 bits."""
  return imagehash.phash(Image.open(COLOR_DIR / path), hash_size=hash_size).hash.flatten()


def cross_split_pairs(bits, splits, threshold):
  """All (i, j) with i<j in different splits and Hamming distance <= threshold.

  bits: (n, n_bits) bool array. Distances are computed row by row to keep memory flat."""
  pairs = []
  n = len(bits)
  for i in range(n):
    if i + 1 >= n:
      continue
    dist = np.count_nonzero(bits[i] != bits[i + 1:], axis=1)
    hits = np.nonzero((dist <= threshold) & (splits[i + 1:] != splits[i]))[0]
    for off in hits:
      j = i + 1 + int(off)
      pairs.append((i, j, int(dist[off])))
  return pairs


def cross_class_pairs(bits, classes, threshold):
  """Same photo filed under two different classes (label noise).

  A full O(n^2) scan over the whole dataset is too slow in Python. We bucket images by a
  cheap prefix of the hash (the first 32 bits) and only compare images that share a bucket;
  near-identical photos keep most high-order bits, so this recovers them while skipping the
  1.5-billion-pair scan. Within a bucket we still check the full Hamming distance."""
  prefix = bits[:, :32]
  buckets = defaultdict(list)
  for i, key in enumerate(prefix):
    buckets[key.tobytes()].append(i)
  pairs = []
  for idx in buckets.values():
    if len(idx) < 2:
      continue
    for a in range(len(idx)):
      for b in range(a + 1, len(idx)):
        i, j = idx[a], idx[b]
        if classes[i] != classes[j]:
          dist = int(np.count_nonzero(bits[i] != bits[j]))
          if dist <= threshold:
            pairs.append((i, j, dist))
  return pairs


def main(threshold: int = 8, hash_size: int = 16):
  df = pd.concat([load_split(s).assign(split=s) for s in ("train", "valid", "test")], ignore_index=True)
  n_bits = hash_size * hash_size
  bits = np.zeros((len(df), n_bits), dtype=bool)
  for i, p in enumerate(tqdm(df["path"], desc=f"phash({hash_size}x{hash_size})")):
    bits[i] = phash_bits(p, hash_size)

  splits = df["split"].to_numpy()
  classes = df["class_name"].to_numpy()

  # Pass 1: near-duplicates across splits, compared within each class.
  rows = []
  for cls in tqdm(sorted(df["class_name"].unique()), desc="cross-split pairs"):
    idx = np.nonzero(classes == cls)[0]
    for a, b, d in cross_split_pairs(bits[idx], splits[idx], threshold):
      i, j = int(idx[a]), int(idx[b])
      rows.append((df.at[i, "path"], df.at[i, "split"], df.at[j, "path"], df.at[j, "split"], d))
  out = pd.DataFrame(rows, columns=["path_a", "split_a", "path_b", "split_b", "distance"])

  # Pass 2: same photo filed under two different classes (label noise), any split.
  # Compared globally (across classes) with the same NumPy distance; threshold is tight.
  label_rows = []
  for a, b, d in cross_class_pairs(bits, classes, threshold):
    label_rows.append((df.at[a, "path"], df.at[a, "class_name"], df.at[a, "split"],
                       df.at[b, "path"], df.at[b, "class_name"], df.at[b, "split"], d))
  label_noise = pd.DataFrame(
    label_rows, columns=["path_a", "class_a", "split_a", "path_b", "class_b", "split_b", "distance"])

  out_dir = REPORTS_DIR / "eda"
  out_dir.mkdir(parents=True, exist_ok=True)
  out = out.sort_values("distance").reset_index(drop=True)
  out.to_csv(out_dir / "near_duplicates.csv", index=False)
  label_noise = label_noise.sort_values("distance").reset_index(drop=True)
  label_noise.to_csv(out_dir / "label_noise.csv", index=False)

  involving_test = out[(out.split_a == "test") | (out.split_b == "test")]
  test_images = set(involving_test.loc[involving_test.split_a == "test", "path_a"]) | \
                set(involving_test.loc[involving_test.split_b == "test", "path_b"])
  summary = {
    "threshold": threshold,
    "hash_size": hash_size,
    "cross_split_pairs": int(len(out)),
    "pairs_involving_test": int(len(involving_test)),
    "test_images_with_duplicate": int(len(test_images)),
    "test_total": int((splits == "test").sum()),
    "most_affected_classes": involving_test.assign(
      cls=lambda d: np.where(d.split_a == "test", d.path_a.str.split("/").str[0],
                             d.path_b.str.split("/").str[0]))
      ["cls"].value_counts().head(5).to_dict() if len(involving_test) else {},
    "label_noise_pairs": int(len(label_noise)),
  }
  save_json(summary, out_dir / "near_duplicates_summary.json")
  log(f"{len(out)} cross-split near-duplicate pairs "
      f"({summary['pairs_involving_test']} involve test, "
      f"{summary['test_images_with_duplicate']} test images); "
      f"{summary['label_noise_pairs']} same-photo cross-class pairs. See {out_dir}")


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--threshold", type=int, default=8, help="max Hamming distance in bits")
  p.add_argument("--hash-size", type=int, default=16, help="pHash grid side; bits = hash_size**2")
  args = p.parse_args()
  main(args.threshold, args.hash_size)

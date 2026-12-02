"""Near-duplicate check between splits with a perceptual hash (risk: inflated test metric).

Images whose pHash differs in <= --threshold bits are reported when they fall in different
splits. The splits are already grouped by leaf id (data.leaf_group); this is the second check.

Usage:
  python -m src.dedup --threshold 4
"""
import argparse
from collections import defaultdict

import imagehash
import pandas as pd
from PIL import Image
from tqdm.auto import tqdm

from .config import COLOR_DIR, REPORTS_DIR
from .data import load_split
from .utils import log, save_json


def main(threshold: int = 4):
  df = pd.concat([load_split(s).assign(split=s) for s in ("train", "valid", "test")], ignore_index=True)
  hashes = [imagehash.phash(Image.open(COLOR_DIR / p)) for p in tqdm(df["path"], desc="phash")]
  df["phash"] = [str(h) for h in hashes]
  buckets = defaultdict(list)
  for i, h in enumerate(df["phash"]):
    buckets[(df.at[i, "class_name"], h[:4])].append(i)
  pairs = []
  for idx in buckets.values():
    for a in range(len(idx)):
      for b in range(a + 1, len(idx)):
        i, j = idx[a], idx[b]
        if df.at[i, "split"] != df.at[j, "split"] and hashes[i] - hashes[j] <= threshold:
          pairs.append((df.at[i, "path"], df.at[i, "split"], df.at[j, "path"], df.at[j, "split"], hashes[i] - hashes[j]))
  out = pd.DataFrame(pairs, columns=["path_a", "split_a", "path_b", "split_b", "distance"])
  out_dir = REPORTS_DIR / "eda"
  out_dir.mkdir(parents=True, exist_ok=True)
  out.to_csv(out_dir / "near_duplicates.csv", index=False)
  df[["path", "split", "phash"]].to_csv(out_dir / "phash.csv", index=False)
  involving_test = int(((out.split_a == "test") | (out.split_b == "test")).sum()) if len(out) else 0
  save_json({"threshold": threshold, "cross_split_pairs": int(len(out)), "pairs_involving_test": involving_test},
            out_dir / "near_duplicates_summary.json")
  log(f"{len(out)} cross-split near-duplicate pairs ({involving_test} involve test). See {out_dir}")


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--threshold", type=int, default=4)
  main(p.parse_args().threshold)

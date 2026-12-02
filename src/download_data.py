"""Download PlantVillage (color and optionally segmented) with a git sparse checkout.

Usage:
  python -m src.download_data              # color only (~1 GB)
  python -m src.download_data --segmented  # color + segmented (experiment E4)
"""
import argparse
import subprocess

from .config import DATA_DIR, PLANTVILLAGE_DIR, PLANTVILLAGE_REPO
from .utils import log


def run(cmd, cwd=None):
  log("$", " ".join(cmd))
  subprocess.run(cmd, cwd=cwd, check=True)


def download(segmented: bool = False):
  target = PLANTVILLAGE_DIR.parent
  folders = ["raw/color"] + (["raw/segmented"] if segmented else [])
  if not (target / ".git").exists():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    run(["git", "clone", "--depth", "1", "--filter=blob:none", "--sparse", PLANTVILLAGE_REPO, str(target)])
  run(["git", "sparse-checkout", "set", *folders], cwd=target)
  for folder in folders:
    path = target / folder
    n_classes = sum(1 for p in path.iterdir() if p.is_dir())
    n_images = sum(1 for p in path.rglob("*") if p.is_file())
    log(f"{folder}: {n_classes} classes, {n_images} images")


if __name__ == "__main__":
  parser = argparse.ArgumentParser()
  parser.add_argument("--segmented", action="store_true", help="also download raw/segmented")
  download(parser.parse_args().segmented)

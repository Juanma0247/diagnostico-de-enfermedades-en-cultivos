"""Classify one or more leaf photos with a checkpoint (.pt) or an ExecuTorch model (.pte).

Usage:
  python -m src.predict --model models/release/e1_mnv3_ce_fp32.pte foto1.jpg foto2.jpg
"""
import argparse
from pathlib import Path

import torch
from PIL import Image

from .config import LABELS_PATH
from .data import eval_transform
from .utils import load_json, log


def load_engine(model_path):
  from .benchmark import PteEngine, TorchEngine
  return PteEngine(model_path) if str(model_path).endswith(".pte") else TorchEngine(model_path)


def predict_image(engine, image: Image.Image, labels, k=3):
  x = eval_transform()(image.convert("RGB")).unsqueeze(0)
  probs = torch.softmax(torch.as_tensor(engine(x)), 1)[0]
  top = torch.topk(probs, k)
  return [(labels[i], float(p)) for p, i in zip(top.values, top.indices)]


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--model", required=True)
  p.add_argument("images", nargs="+")
  a = p.parse_args()
  classes = sorted(load_json(LABELS_PATH)["classes"], key=lambda c: c["index"])
  engine = load_engine(a.model)
  for img in a.images:
    log(Path(img).name)
    for c, prob in predict_image(engine, Image.open(img), classes):
      log(f"  {prob:6.1%}  {c.get('nombre', c['id'])}")

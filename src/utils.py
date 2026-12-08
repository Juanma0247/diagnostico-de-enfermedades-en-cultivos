import json
import random
import sys
from pathlib import Path

import numpy as np
import torch


def log(*args):
  print(*args, flush=True, file=sys.stdout)


def set_seed(seed: int):
  random.seed(seed)
  np.random.seed(seed)
  torch.manual_seed(seed)
  torch.cuda.manual_seed_all(seed)


def get_device(prefer: str = "auto") -> torch.device:
  if prefer != "auto":
    return torch.device(prefer)
  if torch.cuda.is_available():
    return torch.device("cuda")
  if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
    return torch.device("mps")
  return torch.device("cpu")


def save_json(data, path: Path):
  path = Path(path)
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def load_json(path: Path):
  return json.loads(Path(path).read_text(encoding="utf-8"))


def file_size_mb(path: Path) -> float:
  return Path(path).stat().st_size / (1024 * 1024)


def experiment_name(checkpoint) -> str:
  """checkpoints/<name>/best.pt -> <name>; release/<name>.pt -> <name>."""
  p = Path(checkpoint)
  return p.stem if p.parent.name == "release" else p.parent.name

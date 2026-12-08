"""Run a src module with GPU speedups (cuDNN autotuning, TF32 matmul, pinned and persistent DataLoader workers).

The wrapped module is not modified: the speedups are applied before it runs.

Usage:
  python -m src.run_fast src.train --name e1_mnv3_ce --arch mobilenet_v3_large --loss ce_smooth --batch-size 128
  python -m src.run_fast src.evaluate --checkpoint models/checkpoints/e1_mnv3_ce/best.pt
"""
import runpy
import sys

import torch
from torch.utils.data import DataLoader

_original_init = DataLoader.__init__


def _fast_init(self, *args, **kwargs):
  kwargs.setdefault("pin_memory", torch.cuda.is_available())
  if kwargs.get("num_workers", 0) > 0:
    kwargs.setdefault("persistent_workers", True)
    kwargs.setdefault("prefetch_factor", 4)
  _original_init(self, *args, **kwargs)


def enable_speedups():
  torch.backends.cudnn.benchmark = True
  torch.set_float32_matmul_precision("high")
  DataLoader.__init__ = _fast_init


if __name__ == "__main__":
  if len(sys.argv) < 2:
    sys.exit(__doc__)
  enable_speedups()
  module = sys.argv[1]
  sys.argv = [module] + sys.argv[2:]
  runpy.run_module(module, run_name="__main__", alter_sys=True)

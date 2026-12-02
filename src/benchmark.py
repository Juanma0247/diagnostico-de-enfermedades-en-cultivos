"""PyTorch vs ExecuTorch: file size, peak memory, CPU latency and prediction agreement (Table 4).

Protocol: same machine, one image per call (1x3x224x224), 10 warm-up runs, then mean and std of
200 runs. Peak memory is measured in a fresh subprocess per engine (peak RSS minus the RSS
after imports), so engines do not contaminate each other.

Usage:
  python -m src.benchmark --checkpoint models/release/e1_mnv3_ce.pt \
      --pte models/release/e1_mnv3_ce_fp32.pte models/release/e1_mnv3_ce_int8.pte --agreement 1000
"""
import argparse
import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import torch

from .config import IMG_SIZE, REPORTS_DIR, ROOT
from .utils import file_size_mb, log, save_json


def peak_rss_mb() -> float:
  if sys.platform == "win32":
    import psutil
    return psutil.Process().memory_info().peak_wset / 2**20
  import resource
  rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
  return rss / 2**20 if sys.platform == "darwin" else rss / 1024


def current_rss_mb() -> float:
  import psutil
  return psutil.Process().memory_info().rss / 2**20


class TorchEngine:
  def __init__(self, checkpoint):
    from .models import load_checkpoint
    torch.set_num_threads(int(os.environ.get("BENCH_THREADS", torch.get_num_threads())))
    self.model, _ = load_checkpoint(checkpoint, "cpu")

  @torch.no_grad()
  def __call__(self, x: torch.Tensor) -> torch.Tensor:
    return self.model(x)


class PteEngine:
  def __init__(self, path):
    from executorch.runtime import Runtime
    self.method = Runtime.get().load_program(str(path)).load_method("forward")

  def __call__(self, x: torch.Tensor) -> torch.Tensor:
    out = self.method.execute([x])
    return out[0] if isinstance(out, (list, tuple)) else out


def make_engine(kind, path):
  return TorchEngine(path) if kind == "torch" else PteEngine(path)


def latency(engine, warmup=10, runs=200):
  x = torch.rand(1, 3, IMG_SIZE, IMG_SIZE)
  for _ in range(warmup):
    engine(x)
  times = []
  for _ in range(runs):
    t0 = time.perf_counter()
    engine(x)
    times.append((time.perf_counter() - t0) * 1000)
  return float(np.mean(times)), float(np.std(times))


def worker(kind, path, warmup, runs):
  if kind == "pte":
    import executorch.runtime  # noqa: F401
  else:
    from . import models  # noqa: F401
  base = current_rss_mb()
  engine = make_engine(kind, path)
  mean, std = latency(engine, warmup, runs)
  print(json.dumps({"latency_ms_mean": mean, "latency_ms_std": std,
                    "peak_memory_mb": peak_rss_mb() - base}))


def run_worker(kind, path, warmup, runs):
  cmd = [sys.executable, "-m", "src.benchmark", "--worker", kind, "--model", str(path),
         "--warmup", str(warmup), "--runs", str(runs)]
  out = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=True).stdout
  return json.loads(out.strip().splitlines()[-1])


def agreement(checkpoint, pte_paths, n_images):
  from .data import LeafDataset, load_split
  from .metrics import compute_metrics
  df = load_split("test")
  if n_images:
    df = df.sample(n=min(n_images, len(df)), random_state=0)
  ds = LeafDataset(df)
  engines = {"pytorch": TorchEngine(checkpoint), **{Path(p).stem: PteEngine(p) for p in pte_paths}}
  probs = {k: [] for k in engines}
  for i in range(len(ds)):
    x = ds[i][0].unsqueeze(0)
    for k, eng in engines.items():
      probs[k].append(torch.softmax(torch.as_tensor(eng(x)), 1)[0].numpy())
  y = df["label"].to_numpy()
  n_classes = len(probs["pytorch"][0])
  ref = np.argmax(probs["pytorch"], 1)
  result = {}
  for k, p in probs.items():
    p = np.stack(p)
    result[k] = {**compute_metrics(y, p, n_classes), "agreement_with_pytorch": float((p.argmax(1) == ref).mean()),
                 "max_abs_prob_diff": float(np.abs(p - np.stack(probs["pytorch"])).max())}
  return result, len(df)


def main(args):
  rows = {"pytorch": {"file_mb": file_size_mb(args.checkpoint), **run_worker("torch", args.checkpoint, args.warmup, args.runs)}}
  for pte in args.pte:
    rows[Path(pte).stem] = {"file_mb": file_size_mb(pte), **run_worker("pte", pte, args.warmup, args.runs)}
  if args.agreement is not None:
    quality, n = agreement(args.checkpoint, args.pte, args.agreement)
    for k, v in quality.items():
      rows[k].update(v)
    rows["_agreement_images"] = n
  rows["_machine"] = {"platform": sys.platform, "torch": torch.__version__, "threads": torch.get_num_threads(),
                      "processor": os.environ.get("PROCESSOR_IDENTIFIER", "")}
  out = Path(args.out or REPORTS_DIR / "benchmark" / f"{Path(args.checkpoint).stem}.json")
  save_json(rows, out)
  for k, v in rows.items():
    if not k.startswith("_"):
      log(f"{k:28s} {v['file_mb']:7.2f} MB | peak {v['peak_memory_mb']:7.1f} MB | "
          f"{v['latency_ms_mean']:6.2f} ± {v['latency_ms_std']:.2f} ms"
          + (f" | F1 {v['f1_macro']:.4f} | agree {v['agreement_with_pytorch']:.4f}" if "f1_macro" in v else ""))
  log(f"saved {out}")


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--checkpoint")
  p.add_argument("--pte", nargs="*", default=[])
  p.add_argument("--agreement", type=int, default=None, help="test images to compare predictions (0 = all)")
  p.add_argument("--warmup", type=int, default=10)
  p.add_argument("--runs", type=int, default=200)
  p.add_argument("--out")
  p.add_argument("--worker", choices=["torch", "pte"])
  p.add_argument("--model")
  a = p.parse_args()
  if a.worker:
    worker(a.worker, a.model, a.warmup, a.runs)
  else:
    main(a)

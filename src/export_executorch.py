"""Export a checkpoint to ExecuTorch (.pte) with the XNNPACK backend, as in class 12.

  torch.export -> to_edge_transform_and_lower(XnnpackPartitioner) -> to_executorch -> .pte

--int8 also writes a post-training quantized model (experiment E6), calibrated on train images.
The model input is RGB in [0, 1], shape 1x3x224x224; the output is logits for the classes.

Usage:
  python -m src.export_executorch --checkpoint models/checkpoints/e1_mnv3_ce/best.pt
  python -m src.export_executorch --checkpoint ... --int8 --calibration 256
"""
import argparse
import os
import shutil
from pathlib import Path

import torch
from torch.export import export

from .config import IMG_SIZE, LABELS_PATH, RELEASE_DIR
from .models import load_checkpoint
from .utils import file_size_mb, log, save_json

EXAMPLE_INPUT = (torch.rand(1, 3, IMG_SIZE, IMG_SIZE),)


def ensure_flatc():
  """The Windows wheel ships flatc.exe but ExecuTorch looks for 'flatc'; point it to the .exe."""
  if os.environ.get("FLATC_EXECUTABLE") or os.name != "nt":
    return
  import executorch.data.bin as bin_pkg
  exe = Path(bin_pkg.__file__).parent / "flatc.exe"
  if exe.exists():
    os.environ["FLATC_EXECUTABLE"] = str(exe)


def lower_to_pte(exported, path: Path):
  ensure_flatc()
  from executorch.backends.xnnpack.partition.xnnpack_partitioner import XnnpackPartitioner
  from executorch.exir import to_edge_transform_and_lower

  program = to_edge_transform_and_lower(exported, partitioner=[XnnpackPartitioner()]).to_executorch()
  path.parent.mkdir(parents=True, exist_ok=True)
  path.write_bytes(program.buffer)
  log(f"saved {path} ({file_size_mb(path):.2f} MB)")
  return path


def export_fp32(model, path: Path):
  return lower_to_pte(export(model, EXAMPLE_INPUT), path)


def calibration_batches(n_images: int, batch_size: int = 32):
  from torch.utils.data import DataLoader

  from .data import LeafDataset, load_split

  df = load_split("train").sample(n=n_images, random_state=0)
  for x, _ in DataLoader(LeafDataset(df), batch_size=batch_size):
    yield x


def export_int8(model, path: Path, n_calibration: int = 256):
  from executorch.backends.xnnpack.quantizer.xnnpack_quantizer import (XNNPACKQuantizer,
                                                                       get_symmetric_quantization_config)
  from torchao.quantization.pt2e.quantize_pt2e import convert_pt2e, prepare_pt2e

  quantizer = XNNPACKQuantizer().set_global(get_symmetric_quantization_config(is_per_channel=True))
  captured = export(model, EXAMPLE_INPUT).module()
  prepared = prepare_pt2e(captured, quantizer)
  with torch.no_grad():
    for x in calibration_batches(n_calibration):
      for i in range(len(x)):
        prepared(x[i:i + 1])
  quantized = convert_pt2e(prepared)
  return lower_to_pte(export(quantized, EXAMPLE_INPUT), path)


def main(checkpoint, out_dir=RELEASE_DIR, int8=False, n_calibration=256):
  model, ckpt = load_checkpoint(checkpoint, "cpu")
  out_dir = Path(out_dir)
  stem = Path(checkpoint).parent.name
  outputs = {"fp32": export_fp32(model, out_dir / f"{stem}_fp32.pte")}
  if int8:
    outputs["int8"] = export_int8(model, out_dir / f"{stem}_int8.pte", n_calibration)
  shutil.copy(checkpoint, out_dir / f"{stem}.pt")
  shutil.copy(LABELS_PATH, out_dir / "classes.json")
  save_json({"checkpoint": str(checkpoint), "arch": ckpt["arch"], "input": [1, 3, IMG_SIZE, IMG_SIZE],
             "input_range": "RGB float in [0, 1], resize short side to 256 then center crop 224",
             "output": "logits", "files": {k: str(v.name) for k, v in outputs.items()}},
            out_dir / f"{stem}_export.json")
  return outputs


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--checkpoint", required=True)
  p.add_argument("--out-dir", default=str(RELEASE_DIR))
  p.add_argument("--int8", action="store_true")
  p.add_argument("--calibration", type=int, default=256)
  a = p.parse_args()
  main(a.checkpoint, a.out_dir, a.int8, a.calibration)

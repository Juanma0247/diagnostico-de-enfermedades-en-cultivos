"""Two-phase transfer learning: head only (backbone frozen), then the full network with a lower LR.

Every epoch writes history.csv and last.pt, and best.pt when valid F1-macro improves, so a
Colab disconnection only loses the current epoch (use --resume).

Usage:
  python -m src.train --name e1_mnv3_ce --arch mobilenet_v3_large --loss ce_smooth
  python -m src.train --name smoke --subset 380 --epochs-head 1 --epochs-full 0 --workers 0
"""
import argparse
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from tqdm.auto import tqdm

from .config import CHECKPOINTS_DIR, SEED
from .data import build_loaders, class_counts, load_class_names
from .losses import LOSSES, build_loss
from .metrics import compute_metrics
from .models import ARCHITECTURES, build_model, count_parameters, set_backbone_trainable
from .plots import plot_curves
from .utils import get_device, log, save_json, set_seed


def run_epoch(model, loader, criterion, device, num_classes, optimizer=None, scheduler=None, scaler=None, desc=""):
  training = optimizer is not None
  model.train(training)
  total_loss, n = 0.0, 0
  all_y, all_p = [], []
  with torch.set_grad_enabled(training):
    for x, y in tqdm(loader, desc=desc, leave=False):
      x, y = x.to(device, non_blocking=True), y.to(device, non_blocking=True)
      with torch.autocast(device.type, enabled=scaler is not None):
        logits = model(x)
        loss = criterion(logits, y)
      if training:
        optimizer.zero_grad(set_to_none=True)
        if scaler is not None:
          scaler.scale(loss).backward()
          scaler.step(optimizer)
          scaler.update()
        else:
          loss.backward()
          optimizer.step()
        scheduler.step()
      total_loss += loss.item() * len(y)
      n += len(y)
      all_y.append(y.cpu().numpy())
      all_p.append(torch.softmax(logits.float(), 1).detach().cpu().numpy())
  metrics = compute_metrics(np.concatenate(all_y), np.concatenate(all_p), num_classes)
  return {"loss": total_loss / max(n, 1), **metrics}


def make_optimizer(model, lr, weight_decay, epochs, steps_per_epoch):
  params = [p for p in model.parameters() if p.requires_grad]
  optimizer = torch.optim.AdamW(params, lr=lr, weight_decay=weight_decay)
  scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=max(1, epochs * steps_per_epoch))
  return optimizer, scheduler


def train(args):
  set_seed(args.seed)
  device = get_device(args.device)
  out_dir = Path(args.out_dir) / args.name
  out_dir.mkdir(parents=True, exist_ok=True)
  class_names = load_class_names()
  num_classes = len(class_names)
  loaders, dfs = build_loaders(args.batch_size, args.workers, subset=args.subset, segmented=args.segmented)
  counts = class_counts(dfs["train"], num_classes)

  model = build_model(args.arch, num_classes, pretrained=not args.no_pretrained).to(device)
  criterion = build_loss(args.loss, counts, smoothing=args.smoothing, gamma=args.gamma).to(device)
  scaler = torch.amp.GradScaler("cuda") if device.type == "cuda" else None
  log(f"device={device} arch={args.arch} params={count_parameters(model):,} loss={args.loss}")
  log(f"train={len(dfs['train'])} valid={len(dfs['valid'])} test={len(dfs['test'])}")

  phases = [("head", args.epochs_head, args.lr_head, False), ("full", args.epochs_full, args.lr_full, True)]
  history, best_f1, start_epoch, bad_epochs = [], -1.0, 0, 0
  last_path = out_dir / "last.pt"
  resume_state = None
  if args.resume and last_path.exists():
    resume_state = torch.load(last_path, map_location=device, weights_only=False)
    model.load_state_dict(resume_state["model"])
    history = resume_state["history"]
    best_f1 = resume_state["best_f1"]
    start_epoch = len(history)
    log(f"resumed from epoch {start_epoch}, best valid F1 {best_f1:.4f}")

  epoch = 0
  for phase, n_epochs, lr, full in phases:
    if n_epochs <= 0:
      continue
    set_backbone_trainable(model, full)
    optimizer, scheduler = make_optimizer(model, lr, args.weight_decay, n_epochs, len(loaders["train"]))
    phase_start = epoch
    if resume_state and phase_start <= start_epoch - 1 < phase_start + n_epochs and resume_state.get("phase") == phase:
      optimizer.load_state_dict(resume_state["optimizer"])
      scheduler.load_state_dict(resume_state["scheduler"])
    for _ in range(n_epochs):
      epoch += 1
      if epoch <= start_epoch:
        continue
      t0 = time.time()
      tr = run_epoch(model, loaders["train"], criterion, device, num_classes, optimizer, scheduler, scaler,
                     f"{phase} {epoch} train")
      va = run_epoch(model, loaders["valid"], criterion, device, num_classes, desc=f"{phase} {epoch} valid")
      row = {"epoch": epoch, "phase": phase, "lr": optimizer.param_groups[0]["lr"], "seconds": round(time.time() - t0, 1)}
      row.update({f"train_{k}": v for k, v in tr.items()})
      row.update({f"valid_{k}": v for k, v in va.items()})
      history.append(row)
      improved = va["f1_macro"] > best_f1
      log(f"epoch {epoch:02d} [{phase}] train loss {tr['loss']:.4f} f1 {tr['f1_macro']:.4f} | "
          f"valid loss {va['loss']:.4f} f1 {va['f1_macro']:.4f} acc {va['accuracy']:.4f} | {row['seconds']}s"
          + (" *" if improved else ""))
      ckpt = {"model": model.state_dict(), "arch": args.arch, "num_classes": num_classes,
              "class_names": class_names, "loss": args.loss, "epoch": epoch, "args": vars(args),
              "valid_metrics": va}
      if improved:
        best_f1, bad_epochs = va["f1_macro"], 0
        torch.save(ckpt, out_dir / "best.pt")
      else:
        bad_epochs += 1
      torch.save({**ckpt, "optimizer": optimizer.state_dict(), "scheduler": scheduler.state_dict(),
                  "history": history, "best_f1": best_f1, "phase": phase}, last_path)
      pd.DataFrame(history).to_csv(out_dir / "history.csv", index=False)
      plot_curves(pd.DataFrame(history), out_dir / "curves.png", title=args.name)
      if phase == "full" and args.patience and bad_epochs >= args.patience:
        log(f"early stopping: {args.patience} epochs without improvement")
        break

  save_json({"name": args.name, "best_valid_f1_macro": best_f1, "epochs": len(history), "args": vars(args)},
            out_dir / "summary.json")
  log(f"done. best valid F1-macro {best_f1:.4f}. files in {out_dir}")
  return out_dir


def parse_args(argv=None):
  p = argparse.ArgumentParser()
  p.add_argument("--name", default="e1_mnv3_ce")
  p.add_argument("--arch", default="mobilenet_v3_large", choices=ARCHITECTURES)
  p.add_argument("--loss", default="ce_smooth", choices=LOSSES)
  p.add_argument("--smoothing", type=float, default=0.1)
  p.add_argument("--gamma", type=float, default=2.0)
  p.add_argument("--epochs-head", type=int, default=3)
  p.add_argument("--epochs-full", type=int, default=15)
  p.add_argument("--lr-head", type=float, default=1e-3)
  p.add_argument("--lr-full", type=float, default=3e-4)
  p.add_argument("--weight-decay", type=float, default=1e-4)
  p.add_argument("--batch-size", type=int, default=64)
  p.add_argument("--workers", type=int, default=2)
  p.add_argument("--patience", type=int, default=5)
  p.add_argument("--subset", type=int, default=None, help="use about N images per split (smoke tests)")
  p.add_argument("--segmented", action="store_true", help="train on raw/segmented (experiment E4)")
  p.add_argument("--no-pretrained", action="store_true")
  p.add_argument("--resume", action="store_true")
  p.add_argument("--device", default="auto")
  p.add_argument("--seed", type=int, default=SEED)
  p.add_argument("--out-dir", default=str(CHECKPOINTS_DIR))
  return p.parse_args(argv)


if __name__ == "__main__":
  train(parse_args())

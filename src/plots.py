from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def plot_curves(history: pd.DataFrame, path: Path, title: str = ""):
  """Train vs valid loss and train vs valid F1-macro (deliverable a)."""
  fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
  for ax, metric, label in ((axes[0], "loss", "Pérdida"), (axes[1], "f1_macro", "F1-macro")):
    ax.plot(history["epoch"], history[f"train_{metric}"], "o-", label="Entrenamiento")
    ax.plot(history["epoch"], history[f"valid_{metric}"], "s-", label="Validación")
    switch = history.index[history["phase"] == "full"]
    if len(switch) and switch[0] > 0:
      ax.axvline(history["epoch"][switch[0]] - 0.5, color="gray", ls="--", lw=1, label="Descongelar red")
    ax.set_xlabel("Época")
    ax.set_ylabel(label)
    ax.grid(alpha=0.3)
    ax.legend()
  fig.suptitle(title)
  fig.tight_layout()
  Path(path).parent.mkdir(parents=True, exist_ok=True)
  fig.savefig(path, dpi=150)
  plt.close(fig)


def plot_confusion(cm: np.ndarray, class_names, path: Path, normalize: bool = True):
  cm = cm.astype(float)
  if normalize:
    cm = cm / np.clip(cm.sum(1, keepdims=True), 1, None)
  n = len(class_names)
  fig, ax = plt.subplots(figsize=(0.35 * n + 4, 0.35 * n + 3))
  im = ax.imshow(cm, cmap="Greens", vmin=0, vmax=1 if normalize else None)
  ax.set_xticks(range(n), class_names, rotation=90, fontsize=7)
  ax.set_yticks(range(n), class_names, fontsize=7)
  ax.set_xlabel("Predicción")
  ax.set_ylabel("Real")
  fig.colorbar(im, fraction=0.03)
  fig.tight_layout()
  Path(path).parent.mkdir(parents=True, exist_ok=True)
  fig.savefig(path, dpi=150)
  plt.close(fig)


def plot_class_distribution(df: pd.DataFrame, path: Path):
  counts = df.groupby(["class_name", "split"]).size().unstack(fill_value=0)
  counts = counts.loc[counts.sum(1).sort_values().index]
  fig, ax = plt.subplots(figsize=(9, 11))
  counts[["train", "valid", "test"]].plot.barh(stacked=True, ax=ax, width=0.8)
  ax.set_xlabel("Imágenes")
  ax.set_ylabel("")
  ax.tick_params(axis="y", labelsize=7)
  ax.grid(axis="x", alpha=0.3)
  fig.tight_layout()
  Path(path).parent.mkdir(parents=True, exist_ok=True)
  fig.savefig(path, dpi=150)
  plt.close(fig)

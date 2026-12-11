"""Figures for reports/ and the presentation.

Colors and the colormap come from the active matplotlib style (in notebook 00, the one loaded by
juanma.py), so the same functions draw in the project palette there and in the default one from the CLI.
Class names are shown in Spanish, read from labels/classes.json.
"""
import json
from functools import lru_cache
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import PowerNorm

from .config import LABELS_PATH

SPLIT_NAMES = {"train": "Entrenamiento", "valid": "Validación", "test": "Prueba"}


@lru_cache(maxsize=1)
def _names_by_id():
  classes = json.loads(Path(LABELS_PATH).read_text(encoding="utf-8"))["classes"]
  return {c["id"]: c["nombre"] for c in classes}


def spanish_name(class_id: str) -> str:
  names = _names_by_id()
  return names.get(class_id) or names.get(class_id.replace("_", " ")) or class_id.replace("___", ": ").replace("_", " ")


def spanish_names(class_ids):
  return [spanish_name(c) for c in class_ids]


def palette():
  return plt.rcParams["axes.prop_cycle"].by_key()["color"]


def _roles():
  # strong, soft and muted colors of the active palette, for highlighting one series against the rest
  colors = palette()
  return colors[0], colors[1 % len(colors)], colors[3 % len(colors)]


def _finish(fig, path):
  if path:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150, bbox_inches="tight")
  # Inside a notebook the figure stays open so plt.show() can display it.
  if "inline" not in matplotlib.get_backend().lower():
    plt.close(fig)
  return fig


def plot_curves(history: pd.DataFrame, path: Path = None, title: str = ""):
  """Train vs valid loss and train vs valid F1-macro (deliverable a)."""
  strong, soft, _ = _roles()
  fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
  for ax, metric, label in ((axes[0], "loss", "Pérdida"), (axes[1], "f1_macro", "F1-macro")):
    ax.plot(history["epoch"], history[f"train_{metric}"], "o-", color=soft, label="Entrenamiento")
    ax.plot(history["epoch"], history[f"valid_{metric}"], "s-", color=strong, label="Validación")
    switch = history.index[history["phase"] == "full"]
    if len(switch) and switch[0] > 0:
      ax.axvline(history["epoch"][switch[0]] - 0.5, color="gray", ls="--", lw=1, label="Descongelar red")
    ax.set_xlabel("Época")
    ax.set_ylabel(label)
    ax.grid(alpha=0.3)
    ax.legend()
  if title:
    fig.suptitle(title)
  fig.tight_layout()
  return _finish(fig, path)


def plot_confusion(cm: np.ndarray, class_names, path: Path = None, normalize: bool = True):
  cm = np.asarray(cm, dtype=float)
  if normalize:
    cm = cm / np.clip(cm.sum(1, keepdims=True), 1, None)
  names = spanish_names(class_names)
  n = len(names)
  cmap = plt.get_cmap(plt.rcParams["image.cmap"]).copy()
  cmap.set_bad("white")
  fig, ax = plt.subplots(figsize=(0.32 * n + 5, 0.32 * n + 4))
  # Empty cells stay white and the power scale lifts small error rates, so the few off-diagonal errors stand out.
  im = ax.imshow(np.ma.masked_equal(cm, 0), cmap=cmap, norm=PowerNorm(0.4, vmin=0, vmax=1 if normalize else cm.max()))
  ax.set_xticks(range(n), names, rotation=90, fontsize=7)
  ax.set_yticks(range(n), names, fontsize=7)
  ax.set_xlabel("Predicción")
  ax.set_ylabel("Real")
  ax.grid(False)
  fig.colorbar(im, fraction=0.03, label="Fracción de la clase real" if normalize else "Imágenes")
  fig.tight_layout()
  return _finish(fig, path)


def plot_class_counts(counts: pd.DataFrame, path: Path = None):
  """Stacked bars per class from a table with train, valid and test columns indexed by class id."""
  counts = counts[["train", "valid", "test"]]
  counts = counts.loc[counts.sum(1).sort_values().index]
  colors = palette()
  fig, ax = plt.subplots(figsize=(9, 11))
  left = np.zeros(len(counts))
  labels = spanish_names(counts.index)
  for split, color in zip(counts.columns, (colors[2 % len(colors)], colors[0], colors[1 % len(colors)])):
    ax.barh(labels, counts[split], left=left, height=0.8, color=color, label=SPLIT_NAMES[split])
    left += counts[split].to_numpy()
  ax.set_xlabel("Imágenes")
  ax.tick_params(axis="y", labelsize=7)
  ax.margins(y=0.01)
  ax.grid(axis="y", visible=False)
  ax.legend(title="Partición", loc="lower right")
  fig.tight_layout()
  return _finish(fig, path)


def plot_class_distribution(df: pd.DataFrame, path: Path = None):
  return plot_class_counts(df.groupby(["class_name", "split"]).size().unstack(fill_value=0), path)


def plot_experiment_comparison(histories: dict, path: Path = None, target: float = 0.95):
  """Validation loss and F1-macro per epoch for several experiments. histories: label -> history DataFrame."""
  colors = palette()
  styles = ["o-", "s--", "^-.", "D:", "v-"]
  fig, axes = plt.subplots(1, 2, figsize=(15, 5))
  for i, (label, history) in enumerate(histories.items()):
    kwargs = {"color": colors[i % len(colors)], "lw": 2.6 if i == 0 else 1.5, "ms": 5 if i == 0 else 4,
              "label": label, "zorder": 3 if i == 0 else 2}
    axes[0].plot(history["epoch"], history["valid_loss"], styles[i % len(styles)], **kwargs)
    axes[1].plot(history["epoch"], history["valid_f1_macro"], styles[i % len(styles)], **kwargs)
  axes[1].axhline(target, color="gray", ls="--", lw=1, label=f"Meta F1 = {target:.2f}".replace(".", ","))
  for ax, title, ylabel in ((axes[0], "Pérdida en validación", "Pérdida"), (axes[1], "F1-macro en validación", "F1-macro")):
    ax.set_title(title)
    ax.set_xlabel("Época")
    ax.set_ylabel(ylabel)
    ax.legend(fontsize=8)
  fig.tight_layout()
  return _finish(fig, path)


def _bar_panel(ax, labels, values, colors, fmt, ylabel="", zoom=False):
  bars = ax.bar(labels, values, color=colors, width=0.6)
  top = max(values)
  if zoom:
    low = min(values)
    span = max(top - low, 0.1)
    ax.set_ylim(max(0, low - 2.5 * span), top + 1.2 * span)
  else:
    ax.set_ylim(0, top * 1.18)
  pad = (ax.get_ylim()[1] - ax.get_ylim()[0]) * 0.02
  for bar, v in zip(bars, values):
    ax.text(bar.get_x() + bar.get_width() / 2, v + pad, fmt(v), ha="center", va="bottom", fontsize=10)
  ax.set_ylabel(ylabel)
  ax.grid(axis="x", visible=False)


def plot_efficiency(table: pd.DataFrame, path: Path = None, note: str = ""):
  """One bar panel per column (size, memory, latency...) with one bar per engine (rows, last = deployed one)."""
  strong, soft, muted = _roles()
  colors = ([muted] * len(table) + [soft, strong])[-len(table):]
  cols = len(table.columns)
  ncols = 2 if cols == 4 else cols
  nrows = (cols + ncols - 1) // ncols
  fig, axes = plt.subplots(nrows, ncols, figsize=(5.6 * ncols, 3.9 * nrows))
  labels = [str(i).replace(" ", "\n", 1) for i in table.index]
  for ax, column in zip(np.atleast_1d(axes).flat, table.columns):
    title, _, unit = column.partition(" (")
    _bar_panel(ax, labels, table[column].tolist(), colors, lambda v: f"{v:.2f}".replace(".", ","), unit.rstrip(")"))
    ax.set_title(title)
  if note:
    fig.text(0.5, 0, note, ha="center", va="top", fontsize=9, color="gray")
  fig.tight_layout()
  return _finish(fig, path)


def plot_int8_calibration(table: pd.DataFrame, path: Path = None, note: str = ""):
  """Q02 vs Q03 (rows): percentage metrics are zoomed so the difference is visible; counts start at zero."""
  strong, _, muted = _roles()
  colors = [muted, strong]
  fig, axes = plt.subplots(1, len(table.columns), figsize=(4.6 * len(table.columns), 4.2))
  labels = list(table.index)
  for ax, column in zip(np.atleast_1d(axes), table.columns):
    title, _, unit = column.partition(" (")
    unit = unit.rstrip(")")
    is_pct = unit == "%"
    fmt = (lambda v: f"{v:.2f} %".replace(".", ",")) if is_pct else (lambda v: f"{v:.0f}")
    _bar_panel(ax, labels, table[column].tolist(), colors, fmt, unit, zoom=is_pct)
    ax.set_title(title)
  if note:
    fig.text(0.5, 0, note, ha="center", va="top", fontsize=9, color="gray")
  fig.tight_layout()
  return _finish(fig, path)


def plot_samples(items, path: Path = None, cols: int = 8):
  """Grid of leaf photos. items: list of (PIL image or array, class id)."""
  rows = (len(items) + cols - 1) // cols
  fig, axes = plt.subplots(rows, cols, figsize=(cols * 2, rows * 2.3))
  for ax in axes.flat:
    ax.axis("off")
  for ax, (image, class_id) in zip(axes.flat, items):
    ax.imshow(image)
    ax.set_title(spanish_name(class_id).replace(": ", "\n", 1), fontsize=7)
  fig.tight_layout()
  return _finish(fig, path)

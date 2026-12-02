import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, f1_score, top_k_accuracy_score


def compute_metrics(y_true, probs, num_classes: int) -> dict:
  y_true = np.asarray(y_true)
  probs = np.asarray(probs)
  y_pred = probs.argmax(1)
  labels = np.arange(num_classes)
  cm = confusion_matrix(y_true, y_pred, labels=labels)
  support = cm.sum(1)
  per_class_acc = np.divide(np.diag(cm), support, out=np.zeros(num_classes), where=support > 0)
  return {
    "accuracy": float(accuracy_score(y_true, y_pred)),
    "f1_macro": float(f1_score(y_true, y_pred, average="macro", labels=labels, zero_division=0)),
    "macro_avg_accuracy": float(per_class_acc[support > 0].mean()),
    "top3_accuracy": float(top_k_accuracy_score(y_true, probs, k=3, labels=labels)) if num_classes > 3 else 1.0,
  }

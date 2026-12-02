"""Losses to compare (E1, E3)."""
import torch
from torch import nn
import torch.nn.functional as F

LOSSES = ("ce_smooth", "ce_weighted", "focal")


class FocalLoss(nn.Module):
  """Lin et al. 2017: down-weights easy examples by (1 - p_t)^gamma."""

  def __init__(self, gamma: float = 2.0, weight: torch.Tensor | None = None):
    super().__init__()
    self.gamma = gamma
    self.register_buffer("weight", weight if weight is not None else None)

  def forward(self, logits, target):
    log_p = F.log_softmax(logits, dim=1)
    log_pt = log_p.gather(1, target.unsqueeze(1)).squeeze(1)
    loss = -((1 - log_pt.exp()) ** self.gamma) * log_pt
    if self.weight is not None:
      loss = loss * self.weight[target]
    return loss.mean()


def inverse_frequency_weights(counts: torch.Tensor) -> torch.Tensor:
  weights = counts.sum() / (len(counts) * counts.clamp(min=1))
  return weights / weights.mean()


def build_loss(name: str, counts: torch.Tensor | None = None, smoothing: float = 0.1, gamma: float = 2.0) -> nn.Module:
  if name == "ce_smooth":
    return nn.CrossEntropyLoss(label_smoothing=smoothing)
  if name == "ce_weighted":
    return nn.CrossEntropyLoss(weight=inverse_frequency_weights(counts))
  if name == "focal":
    return FocalLoss(gamma=gamma)
  raise ValueError(f"unknown loss {name!r}, choose from {LOSSES}")

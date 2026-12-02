"""Architectures to compare (E1, E2). All start from ImageNet weights.

The ImageNet normalization is the first layer of every model, so the exported .pte, the
Space and the Android app receive plain RGB in [0, 1] and cannot drift from training.
"""
import torch
from torch import nn
from torchvision import models

from .config import IMAGENET_MEAN, IMAGENET_STD

ARCHITECTURES = ("mobilenet_v3_large", "mobilenet_v2", "resnet18")


class Normalize(nn.Module):
  def __init__(self, mean=IMAGENET_MEAN, std=IMAGENET_STD):
    super().__init__()
    self.register_buffer("mean", torch.tensor(mean).view(1, 3, 1, 1))
    self.register_buffer("std", torch.tensor(std).view(1, 3, 1, 1))

  def forward(self, x):
    return (x - self.mean) / self.std


class LeafClassifier(nn.Module):
  def __init__(self, backbone: nn.Module, head_name: str):
    super().__init__()
    self.normalize = Normalize()
    self.backbone = backbone
    self.head_name = head_name

  def forward(self, x):
    return self.backbone(self.normalize(x))

  def head(self) -> nn.Module:
    return getattr(self.backbone, self.head_name)


def build_model(arch: str, num_classes: int, pretrained: bool = True, dropout: float = 0.2) -> LeafClassifier:
  if arch == "mobilenet_v3_large":
    net = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.DEFAULT if pretrained else None)
    net.classifier[2] = nn.Dropout(dropout)
    net.classifier[3] = nn.Linear(net.classifier[3].in_features, num_classes)
    return LeafClassifier(net, "classifier")
  if arch == "mobilenet_v2":
    net = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.DEFAULT if pretrained else None)
    net.classifier = nn.Sequential(nn.Dropout(dropout), nn.Linear(net.last_channel, num_classes))
    return LeafClassifier(net, "classifier")
  if arch == "resnet18":
    net = models.resnet18(weights=models.ResNet18_Weights.DEFAULT if pretrained else None)
    net.fc = nn.Sequential(nn.Dropout(dropout), nn.Linear(net.fc.in_features, num_classes))
    return LeafClassifier(net, "fc")
  raise ValueError(f"unknown architecture {arch!r}, choose from {ARCHITECTURES}")


def set_backbone_trainable(model: LeafClassifier, trainable: bool):
  for p in model.backbone.parameters():
    p.requires_grad = trainable
  for p in model.head().parameters():
    p.requires_grad = True


def count_parameters(model: nn.Module) -> int:
  return sum(p.numel() for p in model.parameters())


def load_checkpoint(path, device="cpu") -> tuple[LeafClassifier, dict]:
  ckpt = torch.load(path, map_location=device, weights_only=False)
  model = build_model(ckpt["arch"], ckpt["num_classes"], pretrained=False)
  model.load_state_dict(ckpt["model"])
  return model.to(device).eval(), ckpt

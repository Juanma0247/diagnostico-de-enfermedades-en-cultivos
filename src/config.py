import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = Path(os.environ.get("PDX_DATA_DIR", ROOT / "data"))
PLANTVILLAGE_DIR = DATA_DIR / "plantvillage_src" / "raw"
COLOR_DIR = PLANTVILLAGE_DIR / "color"
SEGMENTED_DIR = PLANTVILLAGE_DIR / "segmented"
SPLITS_DIR = ROOT / "splits"
LABELS_PATH = ROOT / "labels" / "classes.json"
MODELS_DIR = ROOT / "models"
CHECKPOINTS_DIR = MODELS_DIR / "checkpoints"
RELEASE_DIR = MODELS_DIR / "release"
REPORTS_DIR = ROOT / "reports"

PLANTVILLAGE_REPO = "https://github.com/spMohanty/PlantVillage-Dataset.git"

SEED = 42
IMG_SIZE = 224
RESIZE_SIZE = 256
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)
SPLIT_FRACTIONS = {"train": 0.70, "valid": 0.15, "test": 0.15}

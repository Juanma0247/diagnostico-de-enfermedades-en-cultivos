"""Package and upload the Space: model.pte + classes.json + test examples + app files.

Usage (from the repo root, after `huggingface-cli login` or with HF_TOKEN set):
  python space/deploy.py --pte models/release/e1_mnv3_ce_fp32.pte --examples 24 --prepare-only
  python space/deploy.py --pte models/release/e1_mnv3_ce_fp32.pte --repo <usuario>/diagnostico-cultivos
"""
import argparse
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config import COLOR_DIR, LABELS_PATH  # noqa: E402
from src.data import load_split  # noqa: E402

SPACE_DIR = ROOT / "space"


def prepare(pte: Path, n_examples: int):
  shutil.copy(pte, SPACE_DIR / "model.pte")
  shutil.copy(LABELS_PATH, SPACE_DIR / "classes.json")
  examples = SPACE_DIR / "examples"
  shutil.rmtree(examples, ignore_errors=True)
  examples.mkdir()
  test = load_split("test")
  picked = test.groupby("label", group_keys=False).apply(lambda g: g.sample(1, random_state=0))
  picked = picked.sample(min(n_examples, len(picked)), random_state=0)
  for _, row in picked.iterrows():
    name = f"{row['class_name'].replace(' ', '_').replace(',', '')}__{Path(row['path']).stem[:8]}.jpg"
    shutil.copy(COLOR_DIR / row["path"], examples / name)
  print(f"space ready in {SPACE_DIR} with {len(picked)} examples", flush=True)


def upload(repo_id: str):
  from huggingface_hub import HfApi
  api = HfApi()
  api.create_repo(repo_id=repo_id, repo_type="space", space_sdk="gradio", exist_ok=True)
  api.upload_folder(folder_path=str(SPACE_DIR), repo_id=repo_id, repo_type="space",
                    ignore_patterns=["deploy.py", "__pycache__/*", "*.pyc", ".gradio/*"],
                    commit_message="Update model and app")
  print(f"https://huggingface.co/spaces/{repo_id}", flush=True)


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--pte", required=True)
  p.add_argument("--examples", type=int, default=24)
  p.add_argument("--repo")
  p.add_argument("--prepare-only", action="store_true")
  a = p.parse_args()
  prepare(Path(a.pte), a.examples)
  if not a.prepare_only:
    upload(a.repo)

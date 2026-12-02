"""Publish the test split as a Hugging Face dataset (imagefolder) so the professor can pick
random samples for the live evaluation.

Usage:
  python -m src.publish_test_set --repo <usuario>/plantvillage-test-grupo4
"""
import argparse
import shutil
import tempfile
from pathlib import Path

from .config import COLOR_DIR, LABELS_PATH
from .data import load_split
from .utils import log


def main(repo_id: str):
  from huggingface_hub import HfApi
  test = load_split("test")
  with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    for _, row in test.iterrows():
      target = root / "test" / row["class_name"] / Path(row["path"]).name
      target.parent.mkdir(parents=True, exist_ok=True)
      shutil.copy(COLOR_DIR / row["path"], target)
    shutil.copy(LABELS_PATH, root / "classes.json")
    test.to_csv(root / "test.csv", index=False)
    (root / "README.md").write_text(
      "---\nlicense: cc-by-sa-4.0\ntask_categories:\n- image-classification\n---\n\n"
      "# PlantVillage, partición de prueba del Grupo 4\n\n"
      f"{len(test)} imágenes del conjunto de prueba (split agrupado por hoja, semilla 42) del proyecto "
      "https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos. "
      "Fuente: PlantVillage (Hughes y Salathé, 2015).\n", encoding="utf-8")
    api = HfApi()
    api.create_repo(repo_id, repo_type="dataset", exist_ok=True)
    api.upload_large_folder(folder_path=str(root), repo_id=repo_id, repo_type="dataset")
  log(f"https://huggingface.co/datasets/{repo_id}")


if __name__ == "__main__":
  p = argparse.ArgumentParser()
  p.add_argument("--repo", required=True)
  main(p.parse_args().repo)

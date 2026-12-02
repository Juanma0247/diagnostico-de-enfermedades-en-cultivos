"""Gradio demo for Hugging Face Spaces: leaf photo -> crop and disease, running the .pte with ExecuTorch.

Preprocessing must match src/data.py eval_transform: resize short side to 256, center crop 224,
RGB float in [0, 1]. ImageNet normalization is inside the exported model.
"""
import json
import time
from pathlib import Path

import gradio as gr
import numpy as np
import torch
from executorch.runtime import Runtime
from PIL import Image

HERE = Path(__file__).parent
MODEL_PATH = HERE / "model.pte"
LABELS = json.loads((HERE / "classes.json").read_text(encoding="utf-8"))
CLASSES = sorted(LABELS["classes"], key=lambda c: c["index"])
EXAMPLES = sorted(str(p) for p in (HERE / "examples").glob("*.jpg"))

method = Runtime.get().load_program(str(MODEL_PATH)).load_method("forward")


def preprocess(image: Image.Image) -> torch.Tensor:
  image = image.convert("RGB")
  w, h = image.size
  if w <= h:
    size = (256, int(256 * h / w))
  else:
    size = (int(256 * w / h), 256)
  image = image.resize(size, Image.BILINEAR)
  w, h = image.size
  left, top = int(round((w - 224) / 2)), int(round((h - 224) / 2))
  image = image.crop((left, top, left + 224, top + 224))
  array = np.asarray(image, dtype=np.float32) / 255.0
  return torch.from_numpy(array.transpose(2, 0, 1)).unsqueeze(0).contiguous()


def classify(image):
  if image is None:
    return {}, "Sube o toma una foto de una hoja."
  x = preprocess(image)
  t0 = time.perf_counter()
  logits = method.execute([x])[0]
  ms = (time.perf_counter() - t0) * 1000
  probs = torch.softmax(torch.as_tensor(logits)[0], 0)
  top = torch.topk(probs, 3)
  ranking = {CLASSES[i]["nombre"]: float(p) for p, i in zip(top.values, top.indices)}
  best = CLASSES[int(top.indices[0])]
  confidence = float(top.values[0])
  lines = [f"### {best['nombre']}", f"**Confianza:** {confidence:.1%}"]
  if best.get("agente"):
    lines.append(f"**Causa:** {best['agente']}")
  lines.append(f"**Qué hacer:** {best['recomendacion']}")
  if confidence < 0.6:
    lines.append("> La confianza es baja: toma otra foto de una sola hoja, bien iluminada y centrada.")
  lines.append(f"\n_{LABELS['aviso']}_  \nInferencia ExecuTorch: {ms:.1f} ms")
  return ranking, "\n\n".join(lines)


with gr.Blocks(title="Diagnóstico de enfermedades en hojas de cultivo") as demo:
  gr.Markdown(
    "# Diagnóstico de enfermedades en hojas de cultivo\n"
    "Clasifica 38 combinaciones de cultivo y enfermedad (PlantVillage) con un modelo MobileNetV3 "
    "exportado con **ExecuTorch**. Proyecto final de Procesamiento Digital de Imágenes, UNAL Manizales, Grupo 4.\n\n"
    "Cultivos: manzano, arándano, cerezo, maíz, vid, naranjo, durazno, pimentón, papa, frambuesa, soya, "
    "calabaza, fresa y tomate. Una foto de otro cultivo recibirá igual una de estas clases."
  )
  with gr.Row():
    with gr.Column():
      image = gr.Image(type="pil", sources=["upload", "webcam", "clipboard"], label="Foto de la hoja")
      button = gr.Button("Diagnosticar", variant="primary")
    with gr.Column():
      label = gr.Label(num_top_classes=3, label="Tres clases más probables")
      details = gr.Markdown()
  button.click(classify, image, [label, details])
  image.upload(classify, image, [label, details])
  if EXAMPLES:
    gr.Examples(EXAMPLES, image, [label, details], fn=classify, cache_examples=False,
                label="Ejemplos del conjunto de prueba")

if __name__ == "__main__":
  demo.launch()

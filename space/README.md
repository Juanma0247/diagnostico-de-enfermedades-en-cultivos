---
title: Diagnóstico de enfermedades en cultivos
emoji: 🌿
colorFrom: green
colorTo: yellow
sdk: gradio
app_file: app.py
pinned: false
license: mit
---

# Diagnóstico de enfermedades en hojas de cultivo

Demo del proyecto final de Procesamiento Digital de Imágenes (UNAL Manizales, Grupo 4).
Clasifica la foto de una hoja en una de las 38 clases de PlantVillage con un MobileNetV3
exportado con ExecuTorch (backend XNNPACK) y ejecutado con `executorch.runtime`.

Código y reproducción: https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos

El resultado es orientativo y no reemplaza el diagnóstico de un agrónomo.

## Validacion local independiente

La aplicacion con E1 FP32 fue validada en Windows CPU con Python 3.10.11 y ExecuTorch 1.5.1.

Resultados: 116 inferencias automatizadas, 4408 logits verificados y 30/30 controles de Gradio.

Consulta [W67.6.4.5.7](https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos/tree/main/reports/validation/W67) para conocer el entorno, las evidencias y el procedimiento de reproduccion.

El lock de Windows no debe utilizarse como requirements portable de Hugging Face.

El despliegue publico sigue pendiente.

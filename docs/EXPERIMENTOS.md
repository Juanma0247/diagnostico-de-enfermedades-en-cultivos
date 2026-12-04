# Experimentos y resultados

Toda métrica nueva se agrega aquí con fecha, responsable, comando y ruta de los archivos (`AGENTS.md`, sección 4). Las particiones son las de `splits/` (agrupadas por hoja, semilla 42).

## Matriz de experimentos

| ID | Configuración | Pregunta | Comando (`python -m src.train ...`) |
| --- | --- | --- | --- |
| Base | MobileNetV3, solo cabeza, 1 época en CPU | ¿Funciona el pipeline de punta a punta? | `--name baseline_mnv3 --epochs-head 1 --epochs-full 0` |
| **E1** | MobileNetV3-Large + CE con smoothing 0,1 | Modelo principal | `--name e1_mnv3_ce --arch mobilenet_v3_large --loss ce_smooth` |
| **E2** | MobileNetV2 + CE smoothing | ¿Qué arquitectura conviene? | `--name e2_mnv2_ce --arch mobilenet_v2` |
| **E2** | ResNet-18 + CE smoothing | ¿Qué arquitectura conviene? | `--name e2_resnet18_ce --arch resnet18` |
| **E3** | MobileNetV3 + Focal Loss (γ = 2) | ¿Qué pérdida conviene? | `--name e3_mnv3_focal --loss focal` |
| **E3** | MobileNetV3 + CE ponderada por frecuencia | ¿Qué pérdida conviene? | `--name e3_mnv3_wce --loss ce_weighted` |
| E4 | MobileNetV3 con la hoja segmentada | ¿Cuánto depende del fondo? | `--name e4_mnv3_segmented --segmented` |
| E5 | E1 y E4 evaluados en PlantDoc | ¿Cuánto cae en campo? | `python -m src.plantdoc --checkpoint ...` |
| E6 | Cuantización INT8 al exportar | ¿Cuánto más se gana? | `python -m src.export_executorch ... --int8` |

Configuración común salvo que se indique: 3 épocas de cabeza (lr 1e-3) + hasta 15 de red completa (lr 3e-4), AdamW, coseno, batch 64, parada temprana con paciencia 5 sobre F1-macro de validación, aumento de datos de `src/data.py`.

## Resultados de clasificación

| Fecha | ID | Quién | Épocas (mejor) | F1 valid | F1 prueba | Exactitud prueba | Exactitud por clase | Top-3 | Tiempo | Archivos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-01 | Base | Juanma | 1 (1) | 0,9184 | 0,9140 | 0,9367 | 0,9095 | 0,9935 | 67 min (CPU i-series, sin GPU) | `reports/metrics/baseline_mnv3/`, `models/release/baseline_mnv3.pt` |

## ExecuTorch frente a PyTorch (Tabla 4)

Protocolo: misma máquina, 1x3x224x224, 10 calentamientos, media y desviación de 200 inferencias. Memoria pico en un proceso aparte por motor. Concordancia = fracción de imágenes de prueba con la misma clase que PyTorch.

| Fecha | Modelo | Máquina | Versión | Tamaño (MB) | Memoria pico (MB) | Latencia (ms) | F1 prueba | Concordancia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-02 | Base | Laptop Juanma (CPU, Windows) | PyTorch | 16,40 | 52,1 | 53,7 ± 17,9 | 0,9117* | 1,000 |
| 2026-12-02 | Base | Laptop Juanma (CPU, Windows) | ExecuTorch FP32 | 16,23 | 34,7 | 20,0 ± 5,3 | 0,9117* | 1,000 |
| 2026-12-02 | Base | Laptop Juanma (CPU, Windows) | ExecuTorch INT8 | 4,34 | 12,7 | 14,0 ± 3,2 | 0,8503* | 0,914 |

\* F1 sobre 1.000 imágenes de prueba (muestra aleatoria, semilla 0). Archivo: `reports/benchmark/baseline_mnv3.json`.

## Validaciones técnicas preliminares

Fecha: 2026-12-03. Responsable: Lee.
Objetivo: verificar la reproducibilidad de la línea base en Windows y Google Colab antes de la exportación definitiva.

| Verificación | Windows | Google Colab |
| --- | --- | --- |
| Python | 3.10.11 | 3.13.18 |
| ExecuTorch | 1.5.1 | 1.5.1 |
| Dependencias importadas | 10/10 | 10/10 |
| Conflictos según pip check | 0 | 0 |
| Archivos con SHA-256 coincidente entre entornos | 4/4 | 4/4 |
| Modelos PTE ejecutados | 3/3 | 3/3 |
| Dimensión de salida | 1 x 38 | 1 x 38 |
| Valores de salida finitos | Sí | Sí |

### Tamaño de los archivos existentes

| Archivo | Bytes | MiB |
| --- | --- | --- |
| `models/release/baseline_mnv3.pt` | 17199755 | 16,4030 |
| `models/release/baseline_mnv3_fp32.pte` | 17019928 | 16,2315 |
| `models/release/baseline_mnv3_int8.pte` | 4554520 | 4,3435 |
| `models/release/android.pte` | 17019928 | 16,2315 |

- Reducción de tamaño INT8 frente a FP32: 73,24 %.
- Factor de compresión: 3,74x.
- `android.pte` y `baseline_mnv3_fp32.pte` tienen el mismo SHA-256.

### Procedimiento de validación

- Instalación: `pip install -r requirements-export.txt --extra-index-url https://download.pytorch.org/whl/cpu`.
- Dependencias: `python -m pip check` e importación de los paquetes principales.
- Integridad: cálculo SHA-256 mediante `hashlib.sha256`.
- Inferencia: ExecuTorch Runtime, `torch.manual_seed(42)`, `torch.set_num_threads(2)` y entrada sintética `torch.rand(1,3,224,224)`.
- FP32 y android.pte predijeron la clase 24; INT8 predijo la clase 37 en ambos entornos.
- Aplicación local: `python space/app.py`, utilizando el modelo FP32 de línea base y las 38 etiquetas originales.

Limitaciones: las pruebas sintéticas verifican funcionamiento y reproducibilidad, no exactitud diagnóstica. No sustituyen el benchmark de la Tabla 4 ni la evaluación sobre el conjunto de prueba. No se realizó una nueva exportación durante esta validación.

## Latencia en celulares (app Android)

| Fecha | Celular | Procesador | RAM | Modelo | Latencia (ms) | Quién |
| --- | --- | --- | --- | --- | --- | --- |

## Notas

- **2026-12-01, línea base:** una sola época entrenando solo la cabeza ya da F1-macro 0,914 en prueba; el top-3 (0,993) muestra que casi siempre la clase correcta está entre las tres primeras. Falta afinar toda la red (E1) para llegar a ≥ 0,95.
- **2026-12-02, ExecuTorch:** FP32 da exactamente las mismas predicciones que PyTorch y es unas 2,7 veces más rápido, con 33 % menos memoria pico. INT8 reduce el archivo a una cuarta parte, pero con 128 imágenes de calibración pierde 6 puntos de F1: Lee debe probar más calibración (512 o más, todas las clases) antes de usarlo en la app. Por ahora `android.pte` es la versión FP32.
- **2026-12-01, particiones:** la agrupación por hoja (`leaf_group`) casi no agrupa (54.129 grupos para 54.305 imágenes), porque los nombres de PlantVillage casi nunca repiten el identificador de la hoja. La revisión con pHash (`src/dedup.py`) es la que realmente detecta casi duplicados. Tarea de Tomás.
- **2026-12-02, casi duplicados (Tomás):** `src/dedup.py` reescrito (pHash 256 bits, todos los pares por clase, ver bitácora). Resultado verificado: **0 pares casi duplicados entre train y test** hasta umbral 16 bits; 1 par en umbral 20 y 2 en 24, ya hojas parecidas y no copias. Sin fuga de datos ni ruido de etiqueta; no se mueve ninguna foto. Archivos: `reports/eda/near_duplicates_summary.json`, `reports/eda/dedup_threshold_scan.csv`. Comando: `python -m src.dedup` (por defecto `--threshold 8 --hash-size 16`).
- **2026-12-02, segmentación clásica E4 (Tomás):** `leaf_mask` mejorada (saturación ∪ ExG ∪ tono cálido). IoU medio vs oficial 0,72 → **0,88**; recall de la hoja 0,75 → **0,98**; IoU<0,8 de 45 % a 20 % (muestra de 73 imágenes, 2 por clase). Comando: `python -m src.segment --eval 2`. Figura: `reports/eda/segmentation_demo.png`. Nota: el entrenamiento E4 de Juan Pablo usa la segmentación **oficial** (`--segmented`); esta es la clásica nuestra para la presentación.
- **2026-12-02, PlantDoc E5 (Tomás):** dataset descargado y mapeo `TO_PLANTVILLAGE` verificado contra las carpetas reales. test: 236 imágenes de campo, 27 de 38 clases; train: 2.342 imágenes, 28 clases. Mapeo correcto (todos los destinos existen en `labels/classes.json`). Limitación: las carpetas "sanas" de PlantDoc se mapean a `___healthy` aunque la hoja de campo pueda estar enferma; leer el número como generalización fuera del dominio, no como métrica limpia. Falta que Juan Pablo corra `python -m src.plantdoc --checkpoint <best.pt>` con E1.

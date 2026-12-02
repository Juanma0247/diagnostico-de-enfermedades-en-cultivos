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

## ExecuTorch frente a PyTorch (Tabla 4)

Protocolo: misma máquina, 1x3x224x224, 10 calentamientos, media y desviación de 200 inferencias. Memoria pico en un proceso aparte por motor. Concordancia = fracción de imágenes de prueba con la misma clase que PyTorch.

| Fecha | Modelo | Máquina | Versión | Tamaño (MB) | Memoria pico (MB) | Latencia (ms) | F1 prueba | Concordancia |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

## Latencia en celulares (app Android)

| Fecha | Celular | Procesador | RAM | Modelo | Latencia (ms) | Quién |
| --- | --- | --- | --- | --- | --- | --- |

## Notas

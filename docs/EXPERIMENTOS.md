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
| E4 | MobileNetV3 con la hoja segmentada | ¿Cuánto depende del fondo? | `--name e4_mnv3_segmented --segmented` (reentrenar); sin reentrenar: `python -m src.evaluate --checkpoint models/release/e1_mnv3_ce.pt --segmented` |
| E5 | E1 y E4 evaluados en PlantDoc | ¿Cuánto cae en campo? | `python -m src.plantdoc --checkpoint ...` |
| E6 | Cuantización INT8 al exportar | ¿Cuánto más se gana? | `python -m src.export_executorch ... --int8` |

Configuración común salvo que se indique: 3 épocas de cabeza (lr 1e-3) + hasta 15 de red completa (lr 3e-4), AdamW, coseno, batch 64, parada temprana con paciencia 5 sobre F1-macro de validación, aumento de datos de `src/data.py`.

## Resultados de clasificación

| Fecha | ID | Quién | Épocas (mejor) | F1 valid | F1 prueba | Exactitud prueba | Exactitud por clase | Top-3 | Tiempo | Archivos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-01 | Base | Juanma | 1 (1) | 0,9184 | 0,9140 | 0,9367 | 0,9095 | 0,9935 | 67 min (CPU i-series, sin GPU) | `reports/metrics/baseline_mnv3/`, `models/release/baseline_mnv3.pt` |
| 2026-12-06 | **E1** MobileNetV3-Large + CE smoothing | Juan Pablo | 12 (10) | 0,9963 | **0,9963** | 0,9978 | 0,9964 | 1,0000 | 74 min (Colab GPU) | `reports/metrics/e1_mnv3_ce/`, `models/release/e1_mnv3_ce.pt` |
| 2026-12-06 | E2 MobileNetV2 + CE smoothing | Juan Pablo | 12 (10) | 0,9950 | 0,9941 | 0,9962 | 0,9943 | 1,0000 | 76 min (Colab GPU) | `reports/metrics/e2_mnv2_ce/` (prueba evaluada por Juanma el 2026-12-08, CPU) |
| 2026-12-07 | E2 ResNet-18 + CE smoothing | Juan Pablo | 12 (12) | 0,9951 | 0,9957 | 0,9971 | 0,9956 | 1,0000 | 73 min (Colab GPU) | `reports/metrics/e2_resnet18_ce/` |
| 2026-12-07 | E3 MobileNetV3-Large + CE ponderada | Juan Pablo | 8 (7) | 0,9934 | 0,9935 | 0,9946 | 0,9942 | 1,0000 | 48 min (Colab GPU) | `reports/metrics/e3_mnv3_wce/` |
| 2026-12-07 | E3 MobileNetV3-Large + Focal (γ = 2) | Juan Pablo | 8 (7) | 0,9923 | 0,9918 | 0,9944 | 0,9909 | 1,0000 | 47 min (Colab GPU) | `reports/metrics/e3_mnv3_focal/` |

## E4 y E5 con el modelo E1 (sin reentrenar)

| Fecha | ID | Quién | Imágenes | Exactitud | F1-macro | Exactitud por clase | Top-3 | Comando | Archivos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2026-12-06 | E1 en prueba normal (referencia) | Juan Pablo | 8.148 | 0,9978 | 0,9963 | 0,9964 | 1,0000 | ver arriba | `reports/metrics/e1_mnv3_ce/test_metrics.json` |
| 2026-12-08 | **E4** E1 en prueba con fondo eliminado | Juanma | 8.148 | 0,7959 | **0,7925** | 0,7656 | 0,9525 | `python -m src.evaluate --checkpoint models/release/e1_mnv3_ce.pt --segmented` | `reports/metrics/e1_mnv3_ce/segmented/` |
| 2026-12-08 | **E5** E1 en PlantDoc (campo), 38 clases | Juanma | 236 (27 clases) | 0,3475 | **0,2306** | 0,3550 | 0,5636 | `python -m src.plantdoc --checkpoint models/release/e1_mnv3_ce.pt` | `reports/metrics/e1_mnv3_ce/plantdoc_metrics.json` |
| 2026-12-08 | E5 restringido a las 27 clases compartidas | Juanma | 236 | 0,3771 | 0,2364 | 0,3850 | 0,6059 | igual | igual |

Máquina: laptop de Juanma, CPU, PyTorch 2.15.0+cpu, checkpoint `models/release/e1_mnv3_ce.pt` (PyTorch, no `.pte`). El E4 del plan (reentrenar con hojas segmentadas) sigue sin correr; esta versión mide cuánto depende **E1** del fondo sin entrenar nada.

Comando (Colab, `notebooks/02_entrenamiento.ipynb`): `python -m src.run_fast src.train --name <ID> --arch <arq> --loss <pérdida> --epochs-head 2 --epochs-full 10 --batch-size 128` (E3 con `--epochs-full 6`), luego `python -m src.run_fast src.evaluate --checkpoint <best.pt>`. Checkpoints en el Drive de Juan Pablo (`MyDrive/diagnostico-cultivos/checkpoints/<ID>/best.pt`). Tabla consolidada: `reports/comparacion_E1_E3/tabla_comparacion_E1_E3.csv`; curvas: `reports/comparacion_E1_E3/curvas_comparativas_E1_E3.png`.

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
| 2026-12-08 | Samsung Galaxy S23 Ultra (SM-S918B), Android 17 | Snapdragon 8 Gen 2 (SM8550) | 12 GB | E1 INT8 Q03 (`android.pte`, app 0.2.0-beta) | 3,6 de media (2 a 7) en 7 fotos; 19 la primera | Juanma |
| 2026-12-04 | Samsung Galaxy S23 Ultra (SM-S918B), Android 17 | Snapdragon 8 Gen 2 (SM8550) | 12 GB | Línea base FP32 (app 0.1.0-beta) | 99 (una foto) | Juanma |
| 2026-12-08 | Motorola Moto e13 | Unisoc T606 | 2 GB | E1 INT8 Q03 (`android.pte`, app 0.2.0-beta) | unos 300 de media (303 en la captura) | Grupo (reportado por Juanma) |
| 2026-12-08 | Xiaomi Redmi 12 | Por confirmar | 4 GB | E1 INT8 Q03 (`android.pte`, app 0.2.0-beta) | 101 (una foto) | Grupo (reportado por Juanma) |
| 2026-12-09 | Xiaomi Redmi 10 | Por confirmar | 4 GB | E1 INT8 Q03 (`android.pte`, app 0.2.0-beta) | 136 (una foto) | Grupo (reportado por Juanma) |

Capturas de cada prueba, por celular: [reports/dispositivos/](../reports/dispositivos/README.md).

Latencia = lo que muestra la app ("Analizada en el teléfono en … ms"): solo `module.forward`, sin decodificar la foto ni redimensionarla. Fotos del álbum `Pictures/PruebasCultivos` (imágenes de prueba de PlantVillage) elegidas con la galería de la app. La primera inferencia tras abrir la app es más lenta porque XNNPACK prepara los pesos.

Prueba cualitativa (2026-12-08): fotos de hojas descargadas de internet, de cultivos y enfermedades que están entre las 38 clases, clasificadas con la app. El diagnóstico fue el esperado; no se guardó un conteo, así que no reemplaza a la evaluación en PlantDoc (E5).

## Notas

- **2026-12-01, línea base:** una sola época entrenando solo la cabeza ya da F1-macro 0,914 en prueba; el top-3 (0,993) muestra que casi siempre la clase correcta está entre las tres primeras. Falta afinar toda la red (E1) para llegar a ≥ 0,95.
- **2026-12-02, ExecuTorch:** FP32 da exactamente las mismas predicciones que PyTorch y es unas 2,7 veces más rápido, con 33 % menos memoria pico. INT8 reduce el archivo a una cuarta parte, pero con 128 imágenes de calibración pierde 6 puntos de F1: Lee debe probar más calibración (512 o más, todas las clases) antes de usarlo en la app. Por ahora `android.pte` es la versión FP32.
- **2026-12-01, particiones:** la agrupación por hoja (`leaf_group`) casi no agrupa (54.129 grupos para 54.305 imágenes), porque los nombres de PlantVillage casi nunca repiten el identificador de la hoja. La revisión con pHash (`src/dedup.py`) es la que realmente detecta casi duplicados. Tarea de Tomás.
- **2026-12-02, casi duplicados (Tomás):** `src/dedup.py` reescrito (pHash 256 bits, todos los pares por clase, ver bitácora). Resultado verificado: **0 pares casi duplicados entre train y test** hasta umbral 16 bits; 1 par en umbral 20 y 2 en 24, ya hojas parecidas y no copias. Sin fuga de datos ni ruido de etiqueta; no se mueve ninguna foto. Archivos: `reports/eda/near_duplicates_summary.json`, `reports/eda/dedup_threshold_scan.csv`. Comando: `python -m src.dedup` (por defecto `--threshold 8 --hash-size 16`).
- **2026-12-02, segmentación clásica E4 (Tomás):** `leaf_mask` mejorada (saturación ∪ ExG ∪ tono cálido). IoU medio vs oficial 0,72 → **0,88**; recall de la hoja 0,75 → **0,98**; IoU<0,8 de 45 % a 20 % (muestra de 73 imágenes, 2 por clase). Comando: `python -m src.segment --eval 2`. Figura: `reports/eda/segmentation_demo.png`. Nota: el entrenamiento E4 de Juan Pablo usa la segmentación **oficial** (`--segmented`); esta es la clásica nuestra para la presentación.
- **2026-12-02, PlantDoc E5 (Tomás):** dataset descargado y mapeo `TO_PLANTVILLAGE` verificado contra las carpetas reales. test: 236 imágenes de campo, 27 de 38 clases; train: 2.342 imágenes, 28 clases. Mapeo correcto (todos los destinos existen en `labels/classes.json`). Limitación: las carpetas "sanas" de PlantDoc se mapean a `___healthy` aunque la hoja de campo pueda estar enferma; leer el número como generalización fuera del dominio, no como métrica limpia. Falta que Juan Pablo corra `python -m src.plantdoc --checkpoint <best.pt>` con E1.

- **2026-12-08, E4 sin reentrenar (Juanma):** con la hoja segmentada oficial de PlantVillage (fondo negro), E1 pasa de F1 0,9963 a **0,7925** (exactitud 0,9978 → 0,7959). El modelo sí usa el fondo o la iluminación del laboratorio: al quitarlo pierde 20 puntos. El top-3 (0,95) muestra que la clase correcta sigue cerca. Lo que más cae son los tomates: Bacterial_spot (F1 0,05, la confunde con Corn Common_rust y Tomato Late_blight), mosaico (0,31), Leaf_Mold (0,38) y Late_blight (0,39), que actúa como clase "imán" (recibe 154 de Yellow_Leaf_Curl, 109 de Leaf_Mold, 107 de Bacterial_spot). Ojo: parte de la caída es cambio de dominio (fondo negro que nunca vio en entrenamiento), no solo dependencia del fondo; separar ambos efectos requiere el E4 reentrenado.
- **2026-12-08, E5 (Juanma):** en fotos de campo de PlantDoc, E1 acierta el 34,8 % (F1-macro 0,23; top-3 0,56); restringido a las 27 clases compartidas, 37,7 %. Es la caída esperada de laboratorio a campo y el hallazgo honesto para la presentación: el 99,6 % vale para fotos tipo PlantVillage (una hoja, fondo uniforme), no para fotos reales. Recordar la limitación del mapeo de Tomás (las carpetas "sanas" de PlantDoc pueden traer hojas enfermas). PlantDoc tiene 5 archivos de prueba con `?` en el nombre que Windows no puede crear; se extrajeron con `?` cambiado por `_` (las 236 imágenes están).
- **2026-12-08, bug de rutas segmentadas (Juanma):** `segmented_path` no encontraba 1.196 de las 54.305 imágenes: toda la clase Corn Common_rust (1.192) tiene en `raw/segmented` un prefijo `<uuid>___` que la versión a color no tiene, y 4 imágenes de entrenamiento no tienen versión segmentada. Nueva función `to_segmented` en `src/data.py` (la usan `build_loaders(segmented=True)` y `src.evaluate --segmented`) que resuelve el prefijo y descarta esas 4 con aviso. Sin esto, el entrenamiento E4 con `--segmented` se caía.

## E6 - Exportacion y optimizacion del modelo final E1

**Fecha:** 2026-12-07 (Colombia; reportes finales del 2026-12-08 UTC).
**Responsable:** Lee.
**Modelo:** `e1_mnv3_ce` (MobileNetV3-Large, CE con label smoothing 0,1).
**Commit experimental:** `44efac60adb1b1848997568539e99bfe81bbd622`.

### Checkpoint y entorno

Checkpoint recibido del responsable de modelado:

- Archivo original: `checkpoints/e1_mnv3_ce/best.pt`.
- Tamano: 17.204.107 bytes.
- SHA-256: `486b93c0b2b7aa4f146e33c02f00dcf24879c62b808c4b3e6c76e35091147e56`.
- Arquitectura: MobileNetV3-Large.
- Salida: 38 logits.
- Entrada: RGB [0,1], tensor 1x3x224x224.
- Normalizacion de ImageNet incluida en el modelo.

Entorno experimental: Google Colab CPU, Linux x86_64,
2 CPU logicas, 12,67 GiB de RAM, Python 3.13.18,
PyTorch 2.14.1+cpu, ExecuTorch 1.5.1+cpu y XNNPACK.

Se conservaron las particiones originales:

| Particion | Imagenes |
| --- | ---: |
| TRAIN | 38010 |
| VALID | 8147 |
| TEST | 8148 |
| Total | 54305 |

No se regeneraron particiones ni se modifico el orden de las clases.

### Exportacion con ExecuTorch

Flujo de exportacion:

`torch.export` -> `to_edge_transform_and_lower` (XNNPACK) -> `to_executorch`.

Se exportaron tres variantes experimentales:

| Variante | Precision | Calibracion | Cobertura | Tamano (MiB) |
| --- | --- | --- | --- | ---: |
| E1 FP32 | FP32 | No requiere | No aplica | 16,2315 |
| E6-Q02 | INT8 | 256 imagenes aleatorias, semilla 0 | 34/38 | 4,3435 |
| E6-Q03 | INT8 | 512 imagenes balanceadas, semilla 42 | 38/38 | 4,3435 |

Q03 utiliza exclusivamente imagenes de TRAIN, con 13 o 14
imagenes por clase, sin solapamiento con VALID ni TEST.

El exportador estratificado conserva el procedimiento original
de cuantizacion y modifica la seleccion de las imagenes
de calibracion mediante un manifiesto fijo.

### Resultados de validacion: seleccion de la cuantizacion

Evaluacion sobre las 8147 imagenes de VALID:

| Variante | Exactitud (%) | F1 macro | Top-3 (%) | Aciertos | Errores |
| --- | ---: | ---: | ---: | ---: | ---: |
| PyTorch | 99,7545 | 0,996338 | 99,9632 | 8127 | 20 |
| FP32 | 99,7545 | 0,996338 | 99,9632 | 8127 | 20 |
| INT8 Q02 | 99,2022 | 0,989625 | 99,9755 | 8082 | 65 |
| INT8 Q03 | 99,4722 | 0,992849 | 99,9755 | 8104 | 43 |

Q03 frente a Q02:

- Mejora de exactitud: +0,2700 puntos porcentuales.
- Mejora de F1 macro: +0,3224 puntos porcentuales.
- Reduccion de errores: 33,85 % (65 a 43).
- F1 por clase: 15 mejoraron, 21 sin cambios y 2 empeoraron.
- Concordancia Top-1 con PyTorch: 99,5949 %.
- Mismo tamano de archivo que Q02.

Q03 se selecciono mediante VALID antes del benchmark definitivo
sobre TEST. No se utilizo TEST para calibrar ni seleccionar
la cuantizacion.

La mejora no puede atribuirse exclusivamente al numero de
imagenes, porque tambien cambiaron la distribucion y la semilla
de calibracion.

Q04 (1024 imagenes) no se ejecuto porque Q03 cumplio los
criterios de aceptacion propuestos.

### Tabla 4 - Benchmark definitivo E1

Evaluacion completa sobre las 8148 imagenes de TEST.
Las tres versiones se midieron en la misma maquina de Colab CPU.

Protocolo: entrada 1x3x224x224, 10 calentamientos,
200 inferencias por motor y `--agreement 0`.

| Version | Tamano (MiB) | Memoria pico incremental (MiB) | Latencia media (ms) | Desv. est. (ms) | F1 macro TEST |
| --- | ---: | ---: | ---: | ---: | ---: |
| PyTorch | 16,41 | 56,05 | 22,82 | 5,57 | 0,996343 |
| ExecuTorch FP32 | 16,23 | 33,53 | 12,20 | 3,11 | 0,996343 |
| ExecuTorch INT8 Q03 | 4,34 | 10,68 | 8,56 | 0,79 | 0,992439 |

### Calidad de clasificacion en TEST

| Version | Exactitud (%) | Exactitud macro (%) | Top-3 (%) | Concordancia Top-1 (%) |
| --- | ---: | ---: | ---: | ---: |
| PyTorch | 99,7791 | 99,6433 | 100,0000 | 100,0000 |
| FP32 | 99,7791 | 99,6433 | 100,0000 | 100,0000 |
| INT8 Q03 | 99,3864 | 99,2772 | 99,9877 | 99,4723 |

PyTorch y FP32 clasificaron correctamente 8130 imagenes.
INT8 Q03 clasifico correctamente 8098 imagenes.

FP32 conserva exactamente la clase predicha por PyTorch
en las 8148 imagenes. INT8 coincide en 8105 imagenes
y difiere en 43.

### Ganancias de eficiencia

| Indicador | PyTorch -> FP32 | PyTorch -> INT8 Q03 |
| --- | ---: | ---: |
| Reduccion de tamano | 1,07 % | 73,53 % |
| Reduccion de memoria incremental | 40,18 % | 80,95 % |
| Reduccion de latencia | 46,51 % | 62,49 % |
| Aceleracion | 1,87x | 2,67x |
| Perdida de exactitud (pp) | 0 | 0,3927 |
| Perdida de F1 macro (pp) | 0 | 0,3905 |

### Criterios de aceptacion propuestos para INT8

| Criterio | Limite | Resultado | Cumple |
| --- | ---: | ---: | --- |
| Tamano (MiB) | <= 5 | 4,3435 | Si |
| Memoria incremental (MiB) | <= 15 | 10,6797 | Si |
| Latencia media (ms) | <= 20 | 8,5578 | Si |
| Perdida de exactitud (pp) | <= 1 | 0,3927 | Si |
| Perdida de F1 macro (pp) | <= 1 | 0,3905 | Si |
| Concordancia Top-1 (%) | >= 99 | 99,4723 | Si |

Resultado: 6/6 criterios propuestos cumplidos.

INT8 Q03 queda seleccionado para integracion Android.
FP32 queda seleccionado para la demostracion web.

La entrega de los modelos, las pruebas en dispositivos Android
y el despliegue online permanecen pendientes.

### Reproducibilidad

Comandos equivalentes con rutas adaptables, desde la raiz
del repositorio y utilizando el checkpoint original.

Exportacion FP32 y Q02:


    python -m src.export_executorch --checkpoint checkpoints/e1_mnv3_ce/best.pt --out-dir exports/E6-Q02 --int8 --calibration 256

### Reproducibilidad de Q03

Exportacion con calibracion estratificada:

    python reports/benchmark/E6-Q03/reproducibility/scripts/export_int8_stratified.py --repo . --checkpoint checkpoints/e1_mnv3_ce/best.pt --manifest reports/benchmark/E6-Q03/calibration/E6-Q03_calibration_512_stratified.csv --manifest-sha256 32263911c2ef1725730dad22942a00bbcf5a102166399c3a11cd5be74216d5f6 --data-dir data --out-dir exports/E6-Q03 --calibration 512 --threads 2

Benchmark oficial:

    python -m src.benchmark --checkpoint checkpoints/e1_mnv3_ce/best.pt --pte exports/E6-Q03/e1_mnv3_ce_fp32.pte exports/E6-Q03/e1_mnv3_ce_int8.pte --agreement 0 --warmup 10 --runs 200 --out benchmark_reproduced.json

Configurar BENCH_THREADS, OMP_NUM_THREADS y MKL_NUM_THREADS
en 2. PDX_DATA_DIR debe apuntar al dataset.

Los comandos utilizan rutas adaptables al entorno local.
La opcion --calibration 512 del exportador original no
reproduce por si sola el muestreo estratificado de Q03.

### Identidad de los modelos

| Modelo | SHA-256 |
| --- | --- |
| PyTorch E1 | 486b93c0b2b7aa4f146e33c02f00dcf24879c62b808c4b3e6c76e35091147e56 |
| FP32 E1 | f7a63cfb1a6093f3e4b5333d8feacee56772f77802fbf5ce61c2fcd9a9d0df90 |
| INT8 Q02 | 71a2742c0eaa3cc9f30d12373c5135bd88955f3b63e5b3af8dadf7f63e81f03f |
| INT8 Q03 | 03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713 |

### Evidencias

- [Benchmark oficial](../reports/benchmark/e1_mnv3_ce.json).
- [Reporte definitivo](../reports/benchmark/E6-Q03/benchmark/analysis/final_benchmark_report.json).
- [Comparacion Q02 y Q03](../reports/benchmark/E6-Q03/validation/comparison_Q02_Q03/comparison_summary.json).
- [Seleccion definitiva](../reports/benchmark/E6-Q03/selection/selected_models.json).
- [Tabla 4](../reports/benchmark/E6-Q03/tables/tabla_4_eficiencia.md).
- [Figuras](../reports/benchmark/E6-Q03/figures/).
- [Manifiesto](../reports/benchmark/E6-Q03/publication_manifest.csv).

El reporte de comparacion Q02/Q03 conserva el estado
provisional de VALID. Los reportes posteriores documentan
la seleccion definitiva y la evaluacion TEST.

### Limitaciones

- Benchmark realizado en CPU x86_64 de Colab, no Android.
- Memoria medida como incremento de RSS, no memoria total.
- Latencia sin preprocesamiento de imagenes.
- Hilos efectivos de XNNPACK no verificados.
- Concordancia Top-3 en TEST no reportada.
- Diferencia maxima de probabilidades INT8: 0,903703.
- Validacion independiente en fotografias de campo pendiente.
- Las mediciones baseline corresponden a otra maquina.
- Validacion en dispositivos Android pendiente.
- Despliegue de inferencia online pendiente.

## Validación funcional de los modelos definitivos E1 en Windows (2026-12-08)

**Responsable:** Lee.

**Checkpoint:** `models/release/e1_mnv3_ce.pt`.

**Variantes:** PyTorch E1, ExecuTorch FP32, INT8 E6-Q03 y `android.pte`.

**Entorno:** Windows x86_64, Python 3.10.11, PyTorch 2.14.1+cpu,
ExecuTorch 1.5.1. Dos hilos configurados en PyTorch.

### Resultados funcionales

| Indicador | Resultado |
| --- | ---: |
| Modelos cargados | 4/4 |
| Entradas sintéticas | 100 |
| Imágenes de ejemplo | 8 |
| Inferencias totales | 432/432 |
| Logits finitos | 16.416/16.416 |
| NaN / Inf | 0 / 0 |
| Criterios funcionales | 19/19 |
| PyTorch–FP32 Top-1 | 108/108 |
| PyTorch–FP32 allclose | 108/108 |
| INT8 Q03–Android PTE igualdad exacta | 108/108 |
| Error absoluto máximo INT8–Android PTE | 0 |

| Comparación | Sintéticas (100) | Imágenes (8) |
| --- | ---: | ---: |
| PyTorch–FP32 Top-1 | 100 % | 100 % |
| PyTorch–INT8 Q03 Top-1 | 96 % | 100 % |
| PyTorch–INT8 Q03 Top-3 ordenado | 0 % | 12,5 % |
| PyTorch–INT8 Q03 conjunto Top-3 | 1 % | 37,5 % |
| INT8 Q03–Android PTE igualdad exacta | 100 % | 100 % |

Los cuatro modelos acertaron la etiqueta esperada en las ocho imágenes
de ejemplo. Las etiquetas se obtuvieron de los nombres de archivo.
Este resultado es descriptivo y no estima la exactitud poblacional.

### Procedimiento y reproducibilidad

Se ejecutaron los scripts de comprobación del entorno, carga de
modelos, validación sintética y validación con imágenes reales,
conservados en `reports/validation/E6-Q03/windows/scripts/`.

Los scripts `validate_synthetic.py` y `validate_real_images.py`
documentan los procedimientos ejecutados. Deben revisarse sus rutas
y parámetros antes de reproducirlos en otro equipo.

El preprocesamiento de las imágenes utiliza `src.data.eval_transform`.
La validación sintética utiliza 100 tensores RGB float32 de dimensiones
1×3×224×224, con semilla 42.

### Integridad y evidencias

- Informe: [windows_functional_validation.json](../reports/validation/E6-Q03/windows/consolidated/windows_functional_validation.json).
- Evidencias: [validación Windows](../reports/validation/E6-Q03/windows/README.md).
- Manifiesto: [publication_manifest.csv](../reports/validation/E6-Q03/windows/publication_manifest.csv).
- Metadatos: [e1_mnv3_ce_export.json](../models/release/e1_mnv3_ce_export.json).
- SHA-256 común de INT8 Q03 y `android.pte`:
  `03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713`.

### Limitaciones

- Las entradas sintéticas no miden exactitud diagnóstica.
- Las ocho imágenes del repositorio no constituyen una evaluación de campo independiente.
- INT8 modifica el orden de predicciones secundarias.
- Los tiempos funcionales en Windows se obtuvieron sin calentamiento y en un proceso compartido; no constituyen un benchmark oficial.
- No se verificó el número efectivo de hilos XNNPACK.
- La ejecución de `android.pte` ocurrió en Windows, no en Android.
- La equivalencia del preprocesamiento Android y la validación física siguen pendientes.

El benchmark oficial E1 sobre 8.148 imágenes TEST permanece como
referencia principal de calidad y eficiencia.

## W67 - Validacion independiente de Gradio E1 FP32

- Fecha: 2026-12-08.
- Responsable: Lee.
- Asignacion: LEE-02.
- Modelo: E1 FP32, preparado localmente en `space/model.pte`.
- Entorno: Windows x86_64, Python 3.10.11, CPU.
- ExecuTorch 1.5.1+cpu, PyTorch 2.14.1+cpu y Gradio 6.33.0.

| Control | Resultado |
| --- | ---: |
| Wheels verificados | 83/83 |
| Distribuciones instaladas, incluido pip | 84 |
| Controles runtime | 21/21 |
| Controles carga del modelo | 19/19 |
| Controles equivalencia | 16/16 |
| Controles Gradio automatizados | 16/16 |
| Controles Gradio manuales | 14/14 |
| Controles finales | 16/16 |
| Inferencias sinteticas | 100 |
| Inferencias reales de referencia | 8 |
| Inferencias callback Gradio | 8 |
| Inferencias automatizadas totales | 116 |
| Logits verificados | 4408 |
| Comparaciones exactas de referencia | 4/4 |
| Logits exactos callback | 304/304 |
| Excepciones de integridad documentadas | 3 |
| Errores de integridad pendientes | 0 |
| Advertencias de integridad pendientes | 0 |
| pip check | PASS |

Procedimiento de instalacion, con el wheelhouse original y un entorno virtual independiente:

```powershell
python -m pip install --no-index --find-links $Wheelhouse --only-binary :all: --require-hashes -r reports/validation/W67/requirements/requirements-offline-lock.txt
python -m pip check
```

Consolidacion historica:

```powershell
powershell.exe -NoProfile -File reports/validation/W67/scripts/W67.6.4.5.7_consolidation_v3.ps1
```

El consolidador requiere las rutas y evidencias locales originales.

Estado: INDEPENDENT_ENVIRONMENT_CONSOLIDATED.

Calificacion: WITH_DOCUMENTED_EXCEPTIONS.

Las ocho imagenes reales se reutilizaron en referencia y Gradio.
Los controles manuales fueron confirmados por el usuario; sus inferencias no se contabilizan.
Se reutilizaron cuatro capturas historicas.
No se trata de un nuevo benchmark de precision diagnostica.
No se valida el alojamiento Linux de Hugging Face ni Android fisico.

Evidencias: [W67.6.4.5.7](../reports/validation/W67/README.md).

# Diagnóstico de enfermedades en hojas de cultivo

Clasificación de imágenes con despliegue en el borde: a partir de la foto de una hoja, el sistema identifica el cultivo y la enfermedad que la afecta (o si está sana), en una demostración en Google Colab y **sin conexión en un celular Android**, en ambos casos con ExecuTorch.

Proyecto final de Procesamiento Digital de Imágenes, Universidad Nacional de Colombia, Sede Manizales. Prof. Lucas Iturriago. **Grupo 4.** Sustentación: 11 de diciembre de 2026.

| Integrante | Rol |
| --- | --- |
| Tomás Rocha Castaño | Datos |
| Juan Pablo Ocampo Santana | Modelado |
| George Lee Yucra Castro | Exportación y nube |
| Juan Manuel Díaz Gómez | Móvil y documentación |

## Enlaces

| Qué | Dónde |
| --- | --- |
| Propuesta y avance (PDF) | [docs/informe/proyecto.pdf](docs/informe/proyecto.pdf) |
| **Demostración del modelo (Colab)** | [Abrir `00_presentacion.ipynb` en Colab](https://colab.research.google.com/github/Juanma0247/diagnostico-de-enfermedades-en-cultivos/blob/main/notebooks/00_presentacion.ipynb): **Entorno de ejecución > Ejecutar todo** y luego la sección 13, "Prueba en vivo", para clasificar imágenes de prueba al azar |
| Conjunto de prueba en Hugging Face | [Rocha21214/plantvillage-test-grupo4](https://huggingface.co/datasets/Rocha21214/plantvillage-test-grupo4) |
| App Android beta (APK) | [Descargar `diagnostico-cultivos.apk`](https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos/releases/latest/download/diagnostico-cultivos.apk) (v0.2.0-beta, modelo E1 INT8 Q03) · [Página con QR y pasos de instalación](https://juanma.cc/projects/built/diagnostico-cultivos) |
| Guía de trabajo por integrante | [GUIA.md](GUIA.md) |
| Estado y pendientes | [docs/ESTADO.md](docs/ESTADO.md) |
| Resultados de experimentos | [docs/EXPERIMENTOS.md](docs/EXPERIMENTOS.md) |
| Benchmark definitivo E1 | [Tabla 4](reports/benchmark/E6-Q03/tables/tabla_4_eficiencia.md) - [Resultados JSON](reports/benchmark/e1_mnv3_ce.json) |
| Proyección del producto | [ROADMAP.md](ROADMAP.md) |

## El problema

Las plagas y enfermedades causan pérdidas de entre 17 y 30 % en cultivos básicos como papa, maíz y arroz (Savary et al., 2019). En Colombia, unas 100.000 familias, la mayoría pequeños productores, viven del cultivo de papa. Para ellos, el diagnóstico depende de la visita de un agrónomo o de enviar muestras a un laboratorio, algo lento, costoso y difícil en zonas rurales con poca conectividad. Un modelo que corra dentro del celular, sin internet, puede dar en segundos una primera orientación sobre qué enfermedad podría ser y qué hacer.

**Pregunta de trabajo:** ¿puede un modelo ligero, ejecutado en el dispositivo, clasificar correctamente el cultivo y la enfermedad a partir de la foto de una hoja, y qué tanto se mantiene ese rendimiento fuera de las condiciones de laboratorio?

## Enfoque

- **Tarea:** clasificación de imágenes (el productor necesita saber *qué tiene* la hoja, no dónde está cada lesión). La segmentación clásica (HSV + Otsu + morfología) se usa como preprocesamiento en el experimento de sesgo de fondo.
- **Datos:** [PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset), 54.305 imágenes, 14 cultivos, 38 clases. Partición 70/15/15 estratificada y **agrupada por hoja** (las fotos de una misma hoja no se reparten entre entrenamiento y prueba). [PlantDoc](https://github.com/pratikkayal/PlantDoc-Dataset) para medir el rendimiento en fotos de campo.
- **Modelo:** MobileNetV3-Large preentrenado en ImageNet (comparado con MobileNetV2 y ResNet-18), transferencia de aprendizaje en dos fases.
- **Pérdida:** entropía cruzada con label smoothing 0,1 (comparada con Focal Loss y entropía cruzada ponderada).
- **Métricas:** F1-macro (principal), exactitud, exactitud promedio por clase, top-3 y matriz de confusión.
- **Despliegue:** ExecuTorch 1.5.1 con backend XNNPACK (FP32 e INT8) en una app Android en Kotlin y en el notebook de presentación de Google Colab, donde se prueba el modelo con imágenes de prueba al azar. El Space de Hugging Face se descartó: no permitió crear la app de Gradio en CPU gratuita (HTTP 402).

## Estado actual

Actualizado el 2026-12-08. Detalle en [docs/ESTADO.md](docs/ESTADO.md).

- ✅ Pipeline completo en `src/`: descarga, particiones, entrenamiento, evaluación, exportación a ExecuTorch, benchmark, segmentación clásica, PlantDoc.
- ✅ Particiones fijas en `splits/` y 38 clases en español con recomendaciones en `labels/classes.json`.
- ✅ Línea base (MobileNetV3, solo cabeza, entrenada en CPU) exportada a `.pte` en `models/release/`.
- ✅ Experimentos E1, E2 y E3 entrenados en Colab con GPU (Juan Pablo): E1, MobileNetV3-Large con CE y *label smoothing*, es el mejor (F1-macro 0,9963 en prueba).
- ✅ Límites de E1 medidos: sin fondo (hoja segmentada, E4) el F1-macro baja a 0,79, y en fotos de campo de PlantDoc (E5) la exactitud es del 34,8 %. El modelo sirve para fotos tipo laboratorio, no todavía para el campo.
- ✅ Aplicación Gradio probada en local.
- ✅ App Android probada en un Samsung S23 Ultra (diagnóstico en unos 100 ms en el teléfono) y publicada como [Release 0.1.0-beta](https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos/releases/tag/v0.1.0-beta).
- ✅ Entornos Windows y Google Colab validados con ExecuTorch 1.5.1.
- ✅ Modelo final E1 exportado a ExecuTorch FP32 e INT8.
- ✅ Comparacion Q02/Q03 sobre 8147 imagenes VALID y seleccion de INT8 Q03 con calibracion balanceada de 512 imagenes de TRAIN.
- ✅ Benchmark definitivo sobre 8148 imagenes TEST; Tabla 4 y evidencias experimentales disponibles en el repositorio.
- ✅ Modelos definitivos E1 incorporados en `models/release/`, con `android.pte` idéntico a INT8 E6-Q03.
- ✅ Validación funcional en Windows: 432 inferencias, 16.416 logits finitos y 19/19 criterios aprobados.
- ✅ Modelos E1 publicados en GitHub y verificados mediante un clon independiente (35/35 archivos, sin diferencias SHA-256).
- ✅ Modelo definitivo `android.pte` (INT8 Q03) entregado a Juanma; recepción confirmada.
- ✅ App Android 0.2.0-beta con E1 INT8 Q03 (APK de 31 MB) publicada como [Release 0.2.0-beta](https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos/releases/tag/v0.2.0-beta).
- ✅ App 0.2.0-beta probada en un Samsung S23 Ultra: 3,6 ms de media por foto con E1 INT8 (19 ms la primera), frente a 99 ms de la línea base FP32.
- ✅ App probada en un Xiaomi Redmi 12 (4 GB de RAM): 101 ms por foto, y en un Xiaomi Redmi 10 (4 GB de RAM): 136 ms por foto. Capturas de cada celular en [reports/dispositivos/](reports/dispositivos/README.md).
- ✅ App probada en un Motorola Moto e13 (2 GB de RAM): unos 300 ms por foto. Con fotos de hojas descargadas de internet de las 38 clases conocidas diagnostica correctamente.
- ✅ Diapositivas de la sustentación en LaTeX Beamer: [docs/presentacion/presentacion.pdf](docs/presentacion/presentacion.pdf) (fuente `presentacion.tex`, guion y tiempos en [GUION.md](docs/presentacion/GUION.md)).
- ✅ Demostración en Google Colab (sección 13 del notebook de presentación): imagen de prueba al azar, por número, lote de 10 o foto propia, clasificada con `android.pte` (ExecuTorch INT8). Reemplaza al Space de Hugging Face.

## Resultados

Se llenan a medida que terminan los experimentos ([docs/EXPERIMENTOS.md](docs/EXPERIMENTOS.md)).

| Modelo | F1-macro valid | F1-macro prueba | Exactitud prueba | Top-3 prueba |
| --- | --- | --- | --- | --- |
| Línea base (MobileNetV3, solo cabeza, 1 época en CPU) | 0,918 | 0,914 | 0,937 | 0,993 |
| **E1: MobileNetV3-Large + CE smoothing** | **0,996** | **0,996** | **0,998** | **1,000** |
| E2: MobileNetV2 + CE smoothing | 0,995 | 0,994 | 0,996 | 1,000 |
| E2: ResNet-18 + CE smoothing | 0,995 | 0,996 | 0,997 | 1,000 |
| E3: MobileNetV3-Large + CE ponderada | 0,993 | 0,994 | 0,995 | 1,000 |
| E3: MobileNetV3-Large + Focal (γ = 2) | 0,992 | 0,992 | 0,994 | 1,000 |

E1 a E3 en Colab con GPU (2 épocas de cabeza y 10 de red completa; E3 con 6 de red completa). Tabla consolidada en [reports/comparacion_E1_E3/](reports/comparacion_E1_E3/tabla_comparacion_E1_E3.csv) y métricas por experimento en `reports/metrics/<experimento>/`. ResNet-18 queda cerca de E1 pero pesa 2,6 veces más (42,8 MB); las pérdidas que compensan el desbalance no mejoran a la CE con *label smoothing*.

**Fuera del laboratorio (E1 sin reentrenar, 2026-12-08):**

| Evaluación | Imágenes | F1-macro | Exactitud | Top-3 |
| --- | --- | --- | --- | --- |
| Prueba normal | 8.148 | 0,996 | 0,998 | 1,000 |
| E4: prueba con la hoja segmentada (sin fondo) | 8.148 | 0,792 | 0,796 | 0,953 |
| E5: PlantDoc, fotos de campo (27 clases) | 236 | 0,231 | 0,348 | 0,564 |

Sin fondo el modelo pierde 20 puntos de F1: se apoya en parte en el fondo o la iluminación del laboratorio. En fotos de campo acierta 1 de cada 3. El 99,8 % vale para fotos tipo PlantVillage, no todavía para el campo. Detalle en [docs/EXPERIMENTOS.md](docs/EXPERIMENTOS.md).

**ExecuTorch frente a PyTorch - linea base (referencia historica)** (misma CPU, 1 imagen por llamada, 200 inferencias):

| Métrica | PyTorch | ExecuTorch FP32 | ExecuTorch INT8 |
| --- | --- | --- | --- |
| Tamaño (MB) | 16,4 | 16,2 | 4,3 |
| Memoria pico (MB) | 52,1 | 34,7 | 12,7 |
| Latencia media (ms) | 53,7 ± 17,9 | 20,0 ± 5,3 | 14,0 ± 3,2 |
| F1-macro (1.000 imágenes de prueba) | 0,912 | 0,912 | 0,850 |

Linea base medida en un portatil con Windows (CPU). Se conserva como referencia historica; no es una comparacion directa con el benchmark E1 realizado en Colab.

### Benchmark definitivo E1 - ExecuTorch (2026-12-07)

MobileNetV3-Large con CE label smoothing, exportado mediante ExecuTorch 1.5.1 y XNNPACK. Evaluacion completa sobre las 8148 imagenes de TEST de PlantVillage.

| Metrica | PyTorch E1 | ExecuTorch FP32 | ExecuTorch INT8 Q03 |
| --- | ---: | ---: | ---: |
| Tamano (MiB) | 16,41 | 16,23 | 4,34 |
| Memoria RSS incremental (MiB) | 56,05 | 33,53 | 10,68 |
| Latencia media (ms) | 22,82 | 12,20 | 8,56 |
| Desviacion estandar (ms) | 5,57 | 3,11 | 0,79 |
| F1-macro TEST | 0,996343 | 0,996343 | 0,992439 |
| Exactitud TEST (%) | 99,7791 | 99,7791 | 99,3864 |
| Concordancia Top-1 con PyTorch (%) | 100 | 100 | 99,4723 |

**Resultados principales:**

- FP32 conserva el F1-macro y el 100 % de las predicciones Top-1 de PyTorch.
- INT8 Q03 reduce el tamano un 73,53 %, la memoria incremental un 80,95 % y la latencia un 62,49 % respecto a PyTorch E1.
- INT8 Q03 es 2,67 veces mas rapido que PyTorch E1, con una perdida de F1-macro de 0,3905 puntos porcentuales.
- La calibracion balanceada Q03 (512 imagenes, 38 clases) mejora el F1-macro de VALID de 0,989625 a 0,992849 respecto a Q02 (256 imagenes aleatorias).
- Q03 cumple los seis criterios experimentales propuestos y se selecciona para integracion Android. FP32 se selecciona para la futura demo web.

![Benchmark definitivo E1](reports/benchmark/E6-Q03/figures/fig_01_eficiencia.png)

**Protocolo:** Google Colab CPU x86_64, PyTorch 2.14.1+cpu, ExecuTorch 1.5.1, 10 calentamientos y 200 inferencias por variante, batch 1. La latencia corresponde a inferencia, no al procesamiento completo de una fotografia. Los hilos efectivos de XNNPACK no se verificaron.

**Limitaciones:** la memoria es RSS incremental, no consumo total del proceso. Estos resultados no corresponden a mediciones en Android ni demuestran rendimiento en condiciones reales de campo. Desde la versión 0.2.0-beta el APK usa INT8 Q03.

**Evidencias:** [Tabla 4](reports/benchmark/E6-Q03/tables/tabla_4_eficiencia.md), [benchmark JSON](reports/benchmark/e1_mnv3_ce.json), [informe definitivo](reports/benchmark/E6-Q03/benchmark/analysis/final_benchmark_report.json) y [registro experimental](docs/EXPERIMENTOS.md).

### Modelos definitivos E1 y validación funcional (2026-12-08)

| Artefacto | Función | Tamaño (MiB) |
| --- | --- | ---: |
| `e1_mnv3_ce.pt` | Referencia PyTorch | 16,41 |
| `e1_mnv3_ce_fp32.pte` | Modelo seleccionado para la futura demo web | 16,23 |
| `e1_mnv3_ce_int8.pte` | Modelo optimizado E6-Q03 | 4,34 |
| `android.pte` | Copia binaria exacta de INT8 Q03 | 4,34 |

Los cuatro artefactos fueron cargados y ejecutados en Windows con
ExecuTorch 1.5.1 para las variantes PTE. Se evaluaron 100 entradas
sintéticas y ocho imágenes de ejemplo del repositorio: 432 inferencias
y 16.416 logits finitos, con 19/19 criterios funcionales aprobados.

PyTorch y FP32 conservaron Top-1 y equivalencia numérica dentro de la
tolerancia evaluada en las 108 entradas. INT8 Q03 y `android.pte`
produjeron logits exactamente iguales en las 108 entradas.

- [Metadatos del modelo](models/release/e1_mnv3_ce_export.json).
- [Evidencias de validación Windows](reports/validation/E6-Q03/windows/README.md).
- [Informe funcional consolidado](reports/validation/E6-Q03/windows/consolidated/windows_functional_validation.json).

Los modelos definitivos y las evidencias funcionales se publicaron en el
[commit 114c4a7](https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos/commit/114c4a74161f501724f6a848f5c9689fcbf9afbe).
La verificación independiente desde GitHub confirmó los 35 archivos
publicados sin diferencias SHA-256. La entrega de `android.pte` a Juanma
y su recepción están confirmadas.

Estas pruebas no sustituyen el benchmark oficial sobre 8.148 imágenes
TEST ni constituyen una validación en Android físico. El APK beta
0.2.0 ya empaqueta este `android.pte`. La inferencia online
sigue pendiente.

## Cómo reproducir

```bash
git clone https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos.git
cd diagnostico-de-enfermedades-en-cultivos
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-export.txt --extra-index-url https://download.pytorch.org/whl/cpu

python -m src.download_data                              # PlantVillage (~1 GB)
python -m src.run_fast src.train --name e1_mnv3_ce --epochs-head 2 --epochs-full 10 --batch-size 128   # GPU recomendada
python -m src.evaluate --checkpoint models/checkpoints/e1_mnv3_ce/best.pt
python -m src.export_executorch --checkpoint models/checkpoints/e1_mnv3_ce/best.pt --int8 --calibration 256
python -m src.benchmark --checkpoint models/release/e1_mnv3_ce.pt \
  --pte models/release/e1_mnv3_ce_fp32.pte models/release/e1_mnv3_ce_int8.pte --agreement 0
```

Para entrenar en Google Colab con GPU: [notebooks/02_entrenamiento.ipynb](notebooks/02_entrenamiento.ipynb) ([abrir en Colab](https://colab.research.google.com/github/Juanma0247/diagnostico-de-enfermedades-en-cultivos/blob/main/notebooks/02_entrenamiento.ipynb)). Todos los notebooks tienen el botón "Abrir en Colab" y clonan el repositorio al arrancar. Las particiones ya vienen en `splits/`; no hace falta regenerarlas.

**Reproduccion de INT8 Q03:** el comando de exportacion anterior utiliza el muestreo aleatorio original de 256 imagenes (Q02), no la calibracion balanceada seleccionada.

Para reproducir Q03 se debe utilizar el checkpoint E1 original, las particiones fijas, el [manifiesto de calibracion](reports/benchmark/E6-Q03/calibration/E6-Q03_calibration_512_stratified.csv) y el [exportador estratificado](reports/benchmark/E6-Q03/reproducibility/scripts/export_int8_stratified.py). El procedimiento completo y los hashes SHA-256 estan en [docs/EXPERIMENTOS.md](docs/EXPERIMENTOS.md).

Los modelos de la línea base se conservan como referencia histórica. Los artefactos definitivos E1 se encuentran en `models/release/`.

Para ver todo el proyecto etapa por etapa (datos, preprocesamiento, modelo, entrenamiento, prueba, tecnologías, exportación y benchmark) sin ejecutar nada: [notebooks/00_presentacion.ipynb](notebooks/00_presentacion.ipynb). Para regenerarlo con otro experimento, cambia `EXPERIMENT` en su primera celda de código y ejecútalo con el entorno de `requirements-export.txt`.

**Usar el modelo ya entrenado:**

```bash
python -m src.predict --model models/release/e1_mnv3_ce_fp32.pte mi_hoja.jpg
python space/deploy.py --pte models/release/e1_mnv3_ce_fp32.pte --prepare-only && python space/app.py
```

**App Android:** `cd android && ./gradlew installDebug` (Android SDK y JDK 17). La compilación copia `models/release/android.pte` y `labels/classes.json` a la app.

## Estructura

```
labels/classes.json   38 clases: nombre en español, agente causal y recomendación
splits/               Particiones fijas train/valid/test (CSV)
src/                  Código: datos, modelos, pérdidas, entrenamiento, evaluación, exportación, benchmark
notebooks/            00 presentación de todo el proyecto y demostración en vivo (sección 13); Colab por rol: 01 datos, 02 entrenamiento, 03 exportación
space/                App de Gradio (validada en local; el Space se descartó)
android/              App Android (Kotlin + Compose + executorch-android)
models/release/       Modelos publicados (.pt y .pte)
reports/              Figuras, métricas y benchmarks
docs/                 Informe LaTeX, estado, experimentos, decisiones, bitácoras, guion de la presentación
```

## Cómo trabajamos

Todos suben directo a `main`. Cada sesión queda registrada en la bitácora del integrante (`docs/bitacora/`) y en `docs/ESTADO.md`. Las reglas para los agentes de IA que usa cada integrante están en [AGENTS.md](AGENTS.md).

## Aviso

El diagnóstico es una orientación inicial y **no reemplaza** a un agrónomo. El modelo solo conoce 38 combinaciones de cultivo y enfermedad de PlantVillage, tomadas en laboratorio; una foto de otro cultivo recibirá igualmente una de esas clases.

## Referencias

- Hughes y Salathé (2015). An open access repository of images on plant health to enable the development of mobile disease diagnostics. arXiv:1511.08060.
- Mohanty, Hughes y Salathé (2016). Using deep learning for image-based plant disease detection. Frontiers in Plant Science 7:1419.
- Singh et al. (2020). PlantDoc: A dataset for visual plant disease detection. CoDS-COMAD.
- Noyan (2022). Uncovering bias in the PlantVillage dataset. arXiv:2206.04374.
- Howard et al. (2019). Searching for MobileNetV3. ICCV.
- Savary et al. (2019). The global burden of pathogens and pests on major food crops. Nature Ecology & Evolution 3:430-439.
- Documentación de ExecuTorch: https://docs.pytorch.org/executorch/stable/
- Material del curso: https://github.com/UN-GCPDS/ProcesamientoDigitalImagenes

## Validacion independiente de la demo web (2026-12-08)

La aplicacion Gradio con el modelo definitivo E1 FP32 fue validada en un entorno Windows CPU independiente.

- 83 dependencias bloqueadas e instaladas offline.
- 116 inferencias automatizadas y 4408 logits verificados.
- Equivalencia exacta con las referencias W66 y W67.
- 16/16 controles automatizados y 14/14 controles manuales de Gradio.
- El despliegue publico en Hugging Face se descartó (HTTP 402); la demostración se hace en Colab.

Evidencias y reproducibilidad: [W67.6.4.5.7](reports/validation/W67/README.md).

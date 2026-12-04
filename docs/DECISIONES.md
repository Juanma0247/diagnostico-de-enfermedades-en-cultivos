# Decisiones del grupo

Registro de decisiones que afectan a más de un rol. La más reciente va primero. Formato: fecha, quién, decisión, por qué, a quién afecta.

### 2026-12-03 · Lee · Espacio de trabajo en Hugging Face
- Decisión: utilizar inicialmente el Static Space público `GL33/diagnostico-cultivos-proyecto` como espacio de trabajo y alojamiento de contenido estático del proyecto.
- Ubicación: https://huggingface.co/spaces/GL33/diagnostico-cultivos-proyecto
- Por qué: la creación de un Space Gradio con CPU Basic desde la cuenta personal devolvió un error HTTP 402 debido a la restricción de suscripción PRO. El alojamiento estático permite disponer de un repositorio remoto sin contratar servicios de pago.
- Alcance: se mantienen MobileNetV3, ExecuTorch 1.5.1, XNNPACK y los modelos `.pte`. La aplicación Gradio ha sido validada localmente en Windows.
- Limitación: el Static Space no ejecuta directamente el runtime nativo de ExecuTorch. La solución para la inferencia online queda pendiente de evaluación y acuerdo del grupo.
- Afecta: Lee (exportación y nube), Juanma (documentación y presentación) y la demostración online del proyecto.

### 2026-12-01 · Juanma · ExecuTorch 1.5.1 en todo el proyecto
- Decisión: exportar con `executorch==1.5.1` (Python) y usar `org.pytorch:executorch-android:1.5.1` en la app.
- Por qué: es la última versión de la librería de Android en Maven Central; un `.pte` exportado con una versión más nueva (pip ya tiene la 1.6.0) puede no cargar en el celular.
- Afecta: Lee (exportación), Juanma (app), el Space.

### 2026-12-01 · Juanma · Normalización de ImageNet dentro del modelo
- Decisión: el modelo empieza con una capa `Normalize`; el Space y la app solo entregan RGB en [0, 1] (lado corto a 256 y recorte central de 224).
- Por qué: un solo punto de verdad para el preprocesamiento; evita el riesgo "diferencia de preprocesamiento entre entrenamiento, Space y app" del documento del proyecto.
- Afecta: todos.

### 2026-12-01 · Juanma · Particiones agrupadas por hoja
- Decisión: `splits/*.csv` con 70/15/15 estratificado por clase y agrupado por la hoja de origen (`StratifiedGroupKFold`, semilla 42). Las fotos y aumentos de una misma hoja quedan en la misma partición.
- Por qué: PlantVillage tiene varias fotos de la misma hoja; separarlas entre train y test infla la métrica (riesgo de la sección 4.2 del documento).
- Afecta: todos. No se regeneran sin acuerdo.

### 2026-12-01 · Grupo · Todos suben directo a `main`
- Decisión: sin ramas, sin pull requests y sin reglas de protección. Si alguien sube algo roto, se arregla con un commit nuevo.
- Por qué: rapidez con el plazo del 11 de diciembre.
- Afecta: todos.

### 2026-12-01 · Grupo · Fuente del dataset
- Decisión: PlantVillage desde el repositorio oficial de los autores (github.com/spMohanty/PlantVillage-Dataset, carpetas `raw/color` y `raw/segmented`), descargado con `python -m src.download_data`.
- Por qué: no requiere cuenta de Kaggle ni tokens, funciona igual en Colab y en local, e incluye la versión segmentada para E4.
- Afecta: todos.

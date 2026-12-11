# Decisiones del grupo

Registro de decisiones que afectan a más de un rol. La más reciente va primero. Formato: fecha, quién, decisión, por qué, a quién afecta.

### 2026-12-11 · Juanma · Paleta azul y figuras de la presentación dibujadas por el notebook 00
- Decisión: el notebook 00 carga al inicio el estilo de `https://juanma.cc/juanma.py` (fuente serif y paleta de azules) y vuelve a dibujar con `src/plots.py` las figuras que usa la presentación, guardándolas en `reports/` con los nombres de siempre. `src/plots.py` ya no fija colores (antes `Greens` y el ciclo por defecto): toma los del estilo activo, muestra las clases en español (`labels/classes.json`) y deja abierta la figura dentro de un notebook para que se vea. Las diapositivas cambian el verde por azul. Las figuras de E6-Q03 se redibujan con los datos de Lee en `reports/benchmark/` sin tocar `reports/benchmark/E6-Q03/figures/`.
- Por qué: un solo diseño en diapositivas, figuras y Colab, y nombres de clase en español como en la app.
- Afecta: a quien ejecute `src.eda`, `src.evaluate` o `src.train` (las figuras salen con los nombres en español y la paleta por defecto de matplotlib; para la paleta azul, ejecutar el notebook 00) y a Lee (sus figuras siguen en su carpeta; la presentación usa las redibujadas).

### 2026-12-08 · Juanma · Cada actualización del repositorio se revisa para la presentación y el Colab; en celulares se mide solo velocidad
- Decisión: la regla 6 de `AGENTS.md` (sección 4) se amplía. En cada actualización del repositorio, sea del tipo que sea, el agente revisa si el cambio va a las diapositivas y al notebook 00 y decide dónde: diapositiva principal (actualizando lo que ya existe), anexo o sección del notebook, cuidando los 20 minutos. El notebook lee los datos de `reports/`. Las pruebas en celulares miden solo velocidad, porque el modelo es el mismo en todos y la exactitud ya se mide en E1, E4 y E5. Sus datos van en `reports/dispositivos/latencias.csv`.
- Por qué: las pruebas en celulares quedaron en `reports/` y en la tabla de la diapositiva de la app, pero no en el notebook ni en un anexo con las capturas. La regla anterior dependía de juzgar qué era "relevante".
- Afecta: a todos y a sus agentes de IA.

### 2026-12-08 · Juanma · Todo cambio relevante se refleja en el Colab de presentación y en las diapositivas
- Decisión: nueva regla en `AGENTS.md` (sección 4, punto 6). Cada resultado, experimento, modelo, hallazgo o decisión que cambie lo que se cuenta en la sustentación se lleva también a `notebooks/00_presentacion.ipynb` (reejecutado, con salidas guardadas) y a `docs/presentacion/presentacion.tex` (PDF recompilado y, si hace falta, el cronograma de `GUION.md`).
- Por qué: la sustentación es en tres días y el notebook 00 y las diapositivas son lo que ve el profesor. Si un número queda solo en `EXPERIMENTOS.md`, la presentación muestra datos viejos (pasó con E4 y E5, que figuraban como pendientes).
- Afecta: a todos y a sus agentes de IA.
- Aplicada por primera vez: E4 y E5 en la nueva diapositiva 11 (Juan Pablo, 1 minuto). Para no pasar de 20 minutos, la demostración baja de 4:30 a 4:00, las conclusiones de 1:00 a 0:45 y el cierre de 0:45 a 0:30.

### 2026-12-08 · Juanma · Diapositivas en LaTeX Beamer y reparto del tiempo
- Decisión: una sola presentación para el grupo en LaTeX Beamer (`docs/presentacion/presentacion.tex`, PDF en la misma carpeta), en lugar de que cada uno prepare sus diapositivas por separado. Cronograma de 20 minutos: Juanma 2:30 al inicio, Tomás 2:30, Juan Pablo 4:00, Lee 3:00, demostración 4:30 (Lee y Juanma) y Juanma 2:45 al cierre.
- Por qué: el informe ya está en LaTeX; las figuras se leen de `reports/`, así que si cambia un número basta con recompilar. El PDF se ve igual en cualquier proyector. Un solo archivo evita estilos distintos y diapositivas que se pisan.
- Afecta: a todos. Cada uno revisa sus diapositivas y su texto en `docs/presentacion/GUION.md`; los cambios se hacen en el `.tex` (o se le piden a Juanma).

### 2026-12-08 · Juanma · Demostración en Google Colab en lugar del Space
- Decisión: la demostración del modelo (entregable e) se hace en Google Colab con `notebooks/00_presentacion.ipynb`, sección 13 "Prueba en vivo". Se descarta el Space de Hugging Face.
- Cómo funciona: el profesor abre el notebook con el botón de Colab, ejecuta todo y en la sección 13 pulsa "Imagen al azar" (o escoge un número de 0 a 8.147, pide 10 al azar o sube una foto). Clasifica con `models/release/android.pte` (E1 INT8 Q03, el mismo de la app) mediante `executorch.runtime`; si ExecuTorch no se instala, usa `e1_mnv3_ce.pt` y lo avisa. Las imágenes salen de `splits/test.csv`; si PlantVillage no está en el equipo, se baja solo esa imagen del dataset público `Rocha21214/plantvillage-test-grupo4` por URL directa, sin sesión.
- Por qué: Hugging Face rechazó crear el Space de Gradio en CPU gratuita (HTTP 402) y el Static Space no ejecuta ExecuTorch. Colab es gratuito, no requiere cuentas del grupo y ya se usaba en el proyecto.
- Probado: en local simulando Colab (sin PlantVillage), imagen por número, al azar, lote de 10 y foto propia: 12 de 12 aciertos, 13 a 20 ms por imagen con ExecuTorch INT8.
- Afecta: Lee (LEE-02 pasa a esta demostración; `space/app.py` queda como validación local) y la presentación (punto 9 del guion).

### 2026-12-08 · Juanma · App con E1 INT8 Q03 y redimensionado en dos pasos
- Decisión: la app 0.2.0-beta empaqueta `models/release/android.pte` (E1 INT8 Q03, sin cambios). En `LeafClassifier.kt` (`toChwFloats`) las fotos grandes se reducen primero a la mitad las veces necesarias y luego con bilineal hasta 256 en el lado corto. La caché del modelo en el teléfono se renueva en cada instalación o actualización de la app, no solo cuando cambia el tamaño.
- Por qué: el bilineal de Android salta píxeles al reducir más de 2 veces, mientras que PIL (`src/data.py`, `space/app.py`) promedia (*antialias*). En una simulación con 380 imágenes de prueba ampliadas a 1024 px, el paso único coincidía con PIL en el 99,47 % de las predicciones y el de dos pasos en el 100 %. La caché por tamaño (pendiente que señaló Lee) habría dejado un modelo viejo si el nuevo pesara lo mismo.
- Contratos: el preprocesamiento sigue siendo el de la sección 5 (lado corto 256, recorte 224, RGB en [0, 1]); solo se acerca más al de Python. No cambian `space/app.py` ni `src/data.py`.
- Afecta: Juanma (app). Lee puede cerrar los pendientes de caché y preprocesamiento de su decisión del 2026-12-08.

### 2026-12-08 · Lee · Entorno independiente y reproducibilidad W67
- Decide: Lee, dentro del alcance de LEE-02.
- Decision: conservar un entorno independiente Windows CPU con 83 dependencias bloqueadas mediante hashes.
- Motivo: reproducir la validacion local sin alterar el entorno principal, los modelos definitivos ni Android.
- El lock especifico de Windows se almacena en `reports/validation/W67/requirements/`, fuera de `space/`.
- Se preservan los bytes originales de las evidencias mediante reglas especificas en `.gitattributes`.
- Las dependencias portables del Space permanecen sin cambios hasta validar el alojamiento objetivo.
- No se modifica el contrato de preprocesamiento, las 38 clases ni la version de ExecuTorch.
- Afecta: exportacion y nube; sin cambios en los contratos compartidos.
- Evidencia: [W67.6.4.5.7](../reports/validation/W67/README.md).
### 2026-12-08 · Lee · Incorporación definitiva de INT8 Q03 para Android
- Decisión: incorporar E1 PyTorch, FP32 e INT8 Q03 en `models/release/`, conservando los artefactos de la línea base.
- Android: reemplazar `android.pte` por una copia binaria exacta de `e1_mnv3_ce_int8.pte`.
- Por qué: Q03 cumple los seis criterios experimentales del benchmark y supera la validación funcional Windows (19/19 criterios).
- Integridad: INT8 Q03 y `android.pte` tienen el mismo SHA-256 y produjeron logits exactamente iguales en las 108 entradas evaluadas.
- Contratos: se conservan las 38 clases, ExecuTorch 1.5.1, XNNPACK, entrada RGB float32 1×3×224×224 y salida en logits.
- Compatibilidad: revisión estática Android aprobada; no se modifica el código Kotlin.
- Pendientes técnicos: verificar la caché del modelo cuando dos versiones tengan igual tamaño, la equivalencia del preprocesamiento y la ejecución en Android físico.
- Entrega: incorporación local y validación Windows completadas; publicación y entrega formal a Juanma pendientes.
- Web: FP32 E1 continúa seleccionado; inferencia online pendiente.
- Evidencias: `reports/validation/E6-Q03/windows/` y `models/release/e1_mnv3_ce_export.json`.
- Afecta: Lee (exportación y nube) y Juanma (integración Android y APK).

### 2026-12-07 · Lee · Seleccion de modelos E1 y E6-Q03
- Decision: utilizar el checkpoint final `e1_mnv3_ce` (MobileNetV3-Large) como referencia para la exportacion con ExecuTorch.
- Android: seleccionar INT8 E6-Q03 como modelo candidato para `models/release/android.pte`.
- Web: seleccionar la variante FP32 para la futura demostracion online.
- Calibracion: 512 imagenes de TRAIN, balanceadas entre las 38 clases, con semilla 42 y manifiesto fijo.
- Por que: Q03 mejora el F1 macro de VALID de 0,989625 a 0,992849 respecto a Q02 y reduce los errores de 65 a 43, manteniendo el mismo tamano.
- Benchmark TEST: 8148 imagenes. INT8 obtiene F1 macro de 0,992439, exactitud de 99,3864 % y concordancia Top-1 de 99,4723 % con PyTorch.
- Eficiencia: 4,34 MiB de archivo, 10,68 MiB de memoria incremental y 8,56 ms de latencia media en Colab CPU.
- Ganancias frente a PyTorch: 73,53 % menos tamano, 80,95 % menos memoria incremental y 62,49 % menos latencia.
- Calidad: perdida de F1 macro de 0,3905 puntos porcentuales. FP32 conserva el F1 y las predicciones Top-1 de PyTorch.
- Criterios: Q03 cumple los seis criterios experimentales propuestos. Q04 (1024 imagenes) no se ejecuta.
- Contratos: se mantienen ExecuTorch 1.5.1, XNNPACK, particiones originales, 38 clases, preprocesamiento y salida en logits.
- Reproducibilidad: conservar el manifiesto de calibracion y el exportador estratificado. El muestreo aleatorio original de 512 imagenes no reproduce Q03.
- Evidencias: `reports/benchmark/E6-Q03/` y `reports/benchmark/e1_mnv3_ce.json`.
- Limitaciones: benchmark en CPU x86_64, no en Android. La memoria es RSS incremental. La validacion en dispositivos reales sigue pendiente.
- Estado: modelos seleccionados experimentalmente; entrega, integracion Android y despliegue online pendientes.
- Nube: se mantiene la decision anterior sobre Hugging Face. El Static Space no constituye una demo de inferencia funcional.
- Afecta: Lee (exportacion y nube), Juanma (integracion Android, APK y presentacion) y Juan Pablo (checkpoint de referencia).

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

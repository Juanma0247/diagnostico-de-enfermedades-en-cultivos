# Guía del proyecto: quién hace qué y cómo

Guía de trabajo del Grupo 4 para el proyecto final de Procesamiento Digital de Imágenes. Cada integrante tiene una sección con sus tareas, los comandos exactos y lo que debe entregar a los demás. Antes de empezar, todos leen la parte común (secciones 1 a 4).

**Entrega y sustentación: viernes 11 de diciembre de 2026.** El profesor tomará al azar imágenes del conjunto de prueba y las clasificará en vivo en la sección 13 del [notebook de presentación en Colab](https://colab.research.google.com/github/Juanma0247/diagnostico-de-enfermedades-en-cultivos/blob/main/notebooks/00_presentacion.ipynb) (el Space de Hugging Face se descartó, ver `docs/DECISIONES.md`).

| Integrante | Rol | Sección |
| --- | --- | --- |
| Tomás | Datos | [5](#5-tomás-datos) |
| Juan Pablo | Modelado | [6](#6-juan-pablo-modelado) |
| Lee | Exportación y nube | [7](#7-lee-exportación-y-nube) |
| Juanma | Móvil y documentación | [8](#8-juanma-móvil-y-documentación) |

## 1. Lo que pide el profesor y quién lo cubre

| Entregable | Responsable principal | Dónde queda |
| --- | --- | --- |
| a) Modelo entrenado con curvas train/valid de pérdida y métrica | Juan Pablo | `reports/metrics/<exp>/`, `docs/EXPERIMENTOS.md` |
| b) Justificación de arquitectura, pérdida y métrica | Juan Pablo (con Juanma para la presentación) | `docs/EXPERIMENTOS.md`, presentación |
| c) Rendimiento en datos de evaluación | Juan Pablo | `reports/metrics/<exp>/test_*` |
| d) Modelo exportado con ExecuTorch | Lee | `models/release/*.pte` |
| e) Demostración del modelo (Colab, sección 13 del notebook 00; reemplaza al Space) | Juanma y Lee | enlace en `README.md` |
| f) Repositorio con código reproducible y README | Juanma (todos aportan) | este repositorio |
| g) Presentación | Juanma integra, todos aportan su parte | `docs/presentacion/` |

La presentación debe mostrar explícitamente los 8 puntos de `docs/presentacion/GUION.md` (problema, tarea, datos, arquitectura/pérdida/métrica, curvas, rendimiento en prueba, ganancia de ExecuTorch y repositorio).

Valor agregado nuestro (no lo exige el profesor): app Android beta sin conexión, experimento de sesgo de fondo (E4), evaluación en fotos de campo con PlantDoc (E5) y cuantización INT8 (E6).

## 2. Preparar el entorno (todos, una vez)

### En tu computador

```bash
git clone https://github.com/Juanma0247/diagnostico-de-enfermedades-en-cultivos.git
cd diagnostico-de-enfermedades-en-cultivos
python -m venv .venv
# Windows: .venv\Scripts\activate    Linux/Mac: source .venv/bin/activate
pip install -r requirements-export.txt --extra-index-url https://download.pytorch.org/whl/cpu
python -m src.download_data            # PlantVillage a color, ~1 GB, unos 15 minutos
```

`requirements.txt` alcanza para datos y entrenamiento; `requirements-export.txt` agrega ExecuTorch 1.5.1, Gradio y Hugging Face Hub. Python 3.10 a 3.13.

### En Google Colab (para entrenar con GPU)

Abre el notebook de tu rol desde GitHub (`Archivo > Abrir notebook > GitHub`, pega la URL del repositorio) y ejecútalo de arriba abajo. La primera celda monta Drive, clona el repositorio en `/content/repo` y crea `MyDrive/diagnostico-cultivos/`, donde quedan checkpoints y resultados entre sesiones.

- `notebooks/01_datos_eda.ipynb`: Tomás.
- `notebooks/02_entrenamiento.ipynb`: Juan Pablo.
- `notebooks/03_exportacion_space.ipynb`: Lee.

### Si usas un agente de IA (Claude Code, Codex, Copilot...)

Ábrelo en la raíz del repositorio y dile quién eres. El agente lee `AGENTS.md` (Claude Code lo carga a través de `CLAUDE.md`), revisa `docs/ESTADO.md` y tu bitácora, y al terminar registra lo que hizo. Un buen primer mensaje: *"Soy Tomás, rol Datos. Revisa el estado del proyecto y mi bitácora y sigamos con mis pendientes de GUIA.md"*.

## 3. Flujo diario (todos)

```bash
git pull --rebase                         # 1. traer lo último
# 2. trabajar
# 3. registrar: entrada en docs/bitacora/<tu-nombre>.md y ajustes en docs/ESTADO.md
git add -A
git commit -m "[rol] qué hiciste"
git pull --rebase && git push             # 4. subir
```

- Todos suben directo a `main`. Si alguien sube algo roto, se arregla con un commit nuevo (nunca `push --force`).
- No se suben datos, checkpoints de entrenamiento ni tokens. Los modelos finales sí (van en `models/release/`).
- Los resultados con números van a `docs/EXPERIMENTOS.md`; las decisiones que afectan a otros, a `docs/DECISIONES.md`.

## 4. Cómo está armado el pipeline

```
PlantVillage (GitHub spMohanty) ─► src.download_data ─► data/plantvillage_src/raw/color
                                   src.data --make-splits ─► splits/*.csv + labels/classes.json
                                   src.train ─► models/checkpoints/<exp>/best.pt + history.csv + curves.png
                                   src.evaluate ─► reports/metrics/<exp>/test_*
                                   src.export_executorch ─► models/release/<exp>_fp32.pte, _int8.pte
                                   src.benchmark ─► reports/benchmark/<exp>.json (Tabla 4)
                       ┌───────────┴───────────┐
               space/deploy.py            android/ (syncModel copia android.pte y classes.json)
         Hugging Face Space (Gradio)      App Android sin conexión
```

Contratos que no se cambian sin avisar (detalle en `AGENTS.md`, sección 5): particiones fijas, orden de `labels/classes.json`, preprocesamiento 256 → recorte 224 → RGB [0, 1] con la normalización dentro del modelo, salida en logits, ExecuTorch 1.5.1.

### Descargar el modelo y correrlo

El modelo publicado está en `models/release/` (viene con el repositorio):

```bash
# Clasificar fotos desde la terminal (con el .pte o con el .pt)
python -m src.predict --model models/release/baseline_mnv3_fp32.pte foto1.jpg foto2.jpg

# Probar el Space en tu computador (abre http://127.0.0.1:7860)
python space/deploy.py --pte models/release/baseline_mnv3_fp32.pte --prepare-only
python space/app.py

# App Android: instalar el APK de la página de Releases de GitHub, o compilarla (sección 8)
```

Cuando el modelo final reemplace a la línea base, cambia el nombre del archivo en estos comandos (`e1_mnv3_ce_fp32.pte`, etc.).

---

## 5. Tomás: Datos

**Objetivo:** que todos entrenen y evalúen sobre los mismos datos, limpios y bien descritos, y preparar los datos de los experimentos E4 (sin fondo) y E5 (fotos de campo).

**Ya está hecho:** descarga (`src/download_data.py`), particiones agrupadas por hoja (`splits/*.csv`, generadas el 2026-12-01) y `labels/classes.json` con nombres en español. Revisa que estén bien antes de que Juan Pablo entrene los experimentos finales.

### Tareas

- [ ] **Revisar las particiones.** Corre `notebooks/01_datos_eda.ipynb` o `python -m src.eda`. Verifica que las 38 clases estén en las tres particiones y que la proporción 70/15/15 se cumpla. Las fotos de una misma hoja quedan en la misma partición (ver `leaf_group` en `src/data.py`); confirma con unos ejemplos que la agrupación tiene sentido.
- [ ] **Análisis exploratorio para la presentación.** Salidas en `reports/eda/`: `class_distribution.png` (desbalance), `samples.png` (una foto por clase), `class_counts.csv` y `summary.json`. Escribe 3 o 4 conclusiones en tu bitácora (clase más pequeña, razón de desbalance, cultivos, tamaño de las imágenes).
- [ ] **Casi duplicados.** `python -m src.dedup --threshold 4`. Si hay pares entre train y test, decide con el grupo si se mueven (anotar en `docs/DECISIONES.md`). Regenerar las particiones invalida los resultados anteriores: hacerlo solo antes del entrenamiento final.
- [ ] **Segmentación clásica (E4).** El entrenamiento ya soporta la versión segmentada oficial (`python -m src.download_data --segmented` y luego `--segmented` en `src.train`). Además, `python -m src.segment --demo 10` compara nuestra segmentación HSV + Otsu + morfología (clases 3 y 4 del curso) con la oficial. Ajusta `leaf_mask` en `src/segment.py` si falla en hojas claras o con manchas grandes, y genera la versión completa con `python -m src.segment --all`.
- [ ] **PlantDoc (E5).** `python -m src.plantdoc --download`. Revisa que el mapeo `TO_PLANTVILLAGE` de `src/plantdoc.py` sea correcto con las carpetas reales y anota cuántas imágenes y clases compartidas quedan.
- [x] **Publicar el conjunto de prueba** en Hugging Face (lo propone el documento del proyecto para la evaluación en vivo): `hf auth login` y luego `python -m src.publish_test_set --repo <usuario>/plantvillage-test-grupo4`. Pasa el enlace a Juanma para el README.
- [ ] **Diapositivas de datos** (punto 3 de la presentación): descripción de PlantVillage, desbalance, partición, limitaciones (sesgo de fondo, brecha de dominio).

**Entregas a otros:** particiones finales confirmadas (a Juan Pablo antes del 3 de diciembre), datos segmentados para E4 y PlantDoc para E5 (a Juan Pablo), enlace del dataset de prueba (a Juanma y Lee).

---

## 6. Juan Pablo: Modelado

**Objetivo:** entrenar el modelo final con F1-macro ≥ 0,95 en prueba, justificar arquitectura, pérdida y métrica con experimentos, y producir las curvas y el reporte en prueba.

**Ya está hecho:** todo el código de entrenamiento (`src/train.py`, `src/models.py`, `src/losses.py`, `src/metrics.py`, `src/evaluate.py`) y una línea base entrenada en CPU (`baseline_mnv3`, ver `docs/EXPERIMENTOS.md`) para que Lee y Juanma puedan avanzar sin esperar.

### Cómo entrenar

En Colab con GPU T4, `notebooks/02_entrenamiento.ipynb`. Cambia `NAME`, `ARCH`, `LOSS` en la celda de configuración. Por línea de comandos:

```bash
python -m src.train --name e1_mnv3_ce --arch mobilenet_v3_large --loss ce_smooth \
  --epochs-head 3 --epochs-full 15 --batch-size 64 --out-dir /content/drive/MyDrive/diagnostico-cultivos/checkpoints
```

- Fase 1 (`--epochs-head`): solo la cabeza, red congelada, `--lr-head 1e-3`.
- Fase 2 (`--epochs-full`): toda la red con `--lr-full 3e-4`, coseno, parada temprana con `--patience 5` sobre el F1-macro de validación.
- Cada época guarda `last.pt`, `best.pt`, `history.csv` y `curves.png`. Si Colab se cae: mismo comando con `--resume`.
- Prueba rápida sin GPU: `--subset 380 --epochs-head 1 --epochs-full 0 --workers 0`.

### Tareas

- [x] **E1 (modelo principal):** MobileNetV3-Large + entropía cruzada con label smoothing 0,1.
- [x] **E2 (arquitectura):** `--arch mobilenet_v2` y `--arch resnet18` con la misma pérdida. Falta correr `src.evaluate` en prueba para `e2_mnv2_ce` (el checkpoint está en el Drive de Juan Pablo).
- [x] **E3 (pérdida):** MobileNetV3 con `--loss focal` y con `--loss ce_weighted`.
- [ ] **E4 (fondo, si da el tiempo):** `--segmented` (necesita `python -m src.download_data --segmented`).
- [ ] **E5 (campo, si da el tiempo):** `python -m src.plantdoc --checkpoint <best.pt>` para E1 y E4.
- [x] **Evaluar en prueba** el modelo elegido: `python -m src.evaluate --checkpoint <best.pt>`. Genera métricas, reporte por clase, matriz de confusión y las confusiones más frecuentes.
- [ ] **Registrar cada experimento** en `docs/EXPERIMENTOS.md` (F1 valid, F1 test, exactitud, top-3, épocas, tiempo) y subir `reports/metrics/<exp>/` y las curvas (`history.csv`, `curves.png`, copiadas a `reports/metrics/<exp>/` por el notebook).
- [x] **Elegir el modelo final** con el grupo (criterio: F1-macro de validación, tamaño y latencia) y anotarlo en `docs/DECISIONES.md`.
- [x] **Entregar el modelo final a Lee:** sube `best.pt` a `models/release/<exp>.pt` (unos 17 MB) o compártelo por la carpeta de Drive del grupo.
- [ ] **Diapositivas** de los puntos 4, 5 y 6 de la presentación: justificación (arquitectura, pérdida, métricas, con la tabla de E1-E3), curvas y rendimiento en prueba.

**Para justificar (punto b):** MobileNetV3 está diseñado para CPU de celular; F1-macro es la métrica principal porque las clases están desbalanceadas y pesa igual cada clase; label smoothing reduce la sobreconfianza en fotos distintas a las de entrenamiento; Focal y CE ponderada son las alternativas para clases minoritarias. Los números de E2 y E3 confirman o cambian esta elección.

---

## 7. Lee: Exportación y nube

**Objetivo:** exportar el modelo final a ExecuTorch, medir cuánto se gana en memoria y tiempo frente a PyTorch (punto 7 de la presentación) y publicar el Hugging Face Space donde el profesor hará la evaluación en vivo.

**Ya está hecho:** `src/export_executorch.py` (FP32 e INT8 con XNNPACK), `src/benchmark.py` (tamaño, memoria pico, latencia, concordancia), `space/app.py` y `space/deploy.py`, y una exportación de la línea base en `models/release/`.

### Comandos

```bash
pip install -r requirements-export.txt
# 1. Exportar (FP32 y cuantizado INT8, E6)
python -m src.export_executorch --checkpoint models/release/e1_mnv3_ce.pt --int8 --calibration 256
# 2. Benchmark (Tabla 4 del documento): 10 calentamientos + 200 inferencias, 1x3x224x224
python -m src.benchmark --checkpoint models/release/e1_mnv3_ce.pt \
  --pte models/release/e1_mnv3_ce_fp32.pte models/release/e1_mnv3_ce_int8.pte --agreement 0
# 3. Space
hf auth login
python space/deploy.py --pte models/release/e1_mnv3_ce_fp32.pte --examples 24 --repo <usuario>/diagnostico-cultivos
```

### Tareas

- [x] ~~**Crear la cuenta/organización de Hugging Face** del grupo (o usar la tuya) y anotar en `docs/DECISIONES.md` dónde vive el Space.~~ Descartado: la demostración se hace en Colab.
- [x] ~~**Publicar el Space con la línea base** desde ya (`models/release/baseline_mnv3_fp32.pte`), para que el enlace exista y se pruebe antes de la revisión en clase. Luego actualizarlo con el modelo final.~~ Descartado: la demostración se hace en Colab.
- [x] **Exportar el modelo final** en FP32 e INT8 y verificar que las predicciones del `.pte` coinciden con PyTorch en todo el conjunto de prueba (`--agreement 0` calcula la concordancia y el F1 de cada versión).
- [x] **Benchmark** en la misma máquina para las tres versiones; si es posible, también en Colab CPU. Llenar la Tabla 4 en `docs/EXPERIMENTOS.md` (tamaño, memoria pico, latencia media y desviación, F1 en prueba).
- [x] **Entregar `android.pte` a Juanma:** copia el `.pte` elegido para el celular (probablemente INT8 si no pierde F1) como `models/release/android.pte`.
- [ ] **Probar la demostración como lo hará el profesor (Colab, sección 13 del notebook 00):** abrir en otro computador o celular, subir 10 imágenes aleatorias del conjunto de prueba (del dataset de Hugging Face de Tomás o de `splits/test.csv`) y anotar aciertos y tiempos en tu bitácora.
- [ ] **Diapositiva del punto 7:** tabla PyTorch vs ExecuTorch FP32 vs INT8 y la explicación del flujo `torch.export → to_edge_transform_and_lower (XNNPACK) → to_executorch`.

**Ojo:** el `.pte` debe exportarse con `executorch==1.5.1` (la versión de `executorch-android` disponible en Maven Central). Si se cambia, avisar a Juanma.

---

## 8. Juanma: Móvil y documentación

**Objetivo:** app Android beta que diagnostique sin conexión en celulares de gama media, mantener el repositorio y su documentación al día, e integrar la presentación.

**Ya está hecho:** estructura del repositorio, `README.md`, `GUIA.md`, `AGENTS.md`, `ROADMAP.md`, informe en LaTeX (`docs/informe/`) y la app (`android/`, Kotlin + Compose + `executorch-android` 1.5.1) que compila y carga `model.pte` y `classes.json` desde `assets/`.

### Compilar e instalar la app

Requisitos: Android Studio (o SDK + JDK 17). La tarea `syncModel` copia `labels/classes.json` y `models/release/android.pte` a `app/src/main/assets/` en cada compilación.

```bash
cd android
./gradlew assembleDebug                     # APK en app/build/outputs/apk/debug/app-debug.apk
./gradlew installDebug                      # instalar en el celular conectado por USB
./deploy.ps1                                # Windows: compila, instala por adb inalámbrico y abre la app (ver encabezado del script)
./gradlew assembleRelease                   # APK de release (llave de debug, solo beta); publicarlo como Release de GitHub con el nombre diagnostico-cultivos.apk:
# gh release create v0.x.y app/build/outputs/apk/release/app-release.apk#diagnostico-cultivos.apk --title "App Android 0.x.y"
```

### Tareas

- [ ] **Probar la app en al menos dos celulares de gama media** (anotar modelo, procesador, RAM y tiempo de inferencia que muestra la app) con hojas reales y con imágenes del conjunto de prueba. Meta: menos de 300 ms por foto.
- [x] **Cambiar al modelo final** cuando Lee deje `models/release/android.pte` y recompilar.
- [x] **Publicar la beta**: `gh release create v0.1.0-beta android/app/build/outputs/apk/release/app-release.apk` y poner el enlace en `README.md`. Con E1: Release `v0.2.0-beta`; el archivo se sube siempre como `diagnostico-cultivos.apk` para que `releases/latest/download/diagnostico-cultivos.apk` no cambie.
- [ ] **Mejoras de la beta** según tiempo: historial de diagnósticos, aviso cuando la foto no parece una hoja, ayudas para tomar la foto, modo oscuro.
- [ ] **README.md**: llenar resultados, enlaces (Space, dataset de prueba, APK) y estado al final de cada día.
- [ ] **Informe** (`docs/informe/proyecto.tex`): mantenerlo al día con resultados y decisiones; compilar con `pdflatex proyecto.tex` dos veces dentro de `docs/informe/` y subir también el PDF.
- [ ] **Presentación**: integrar las diapositivas de todos siguiendo `docs/presentacion/GUION.md`, cuidar que los 8 puntos obligatorios estén explícitos y organizar el ensayo del 10 de diciembre con muestras aleatorias del conjunto de prueba.
- [ ] **ROADMAP.md**: mantener la proyección del producto para mostrarla al cierre de la presentación.

---

## 9. Cronograma

| Fechas | Tomás | Juan Pablo | Lee | Juanma |
| --- | --- | --- | --- | --- |
| 1-2 dic | Revisar particiones, EDA | Correr E1 en Colab | Space con la línea base | App con la línea base, docs |
| 3-5 dic | Duplicados, segmentación E4, PlantDoc | E2, E3, elegir modelo | Exportar E1, benchmark | Pruebas en celulares |
| 6-8 dic | Dataset de prueba en HF, diapositivas | E4, E5, reporte en prueba | Modelo final al Space y `android.pte`, E6 | App con el modelo final, release beta |
| 9-10 dic | Ensayo | Ensayo | Prueba del Space en vivo | README, informe y presentación finales, ensayo |
| 11 dic | Sustentación | Sustentación | Sustentación | Sustentación |

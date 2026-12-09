# AGENTS.md

Instrucciones para cualquier agente de IA (Claude Code, Codex, Copilot, Cursor, Gemini, etc.) que trabaje en este repositorio en nombre de un integrante del Grupo 4. `CLAUDE.md` solo redirige aquí: este es el único archivo de reglas.

## 1. Qué es este proyecto

Proyecto final de Procesamiento Digital de Imágenes (UNAL Manizales, Prof. Lucas Iturriago). Clasificador de enfermedades en hojas de cultivo (PlantVillage, 38 clases) con MobileNetV3, exportado con ExecuTorch, demostrado en Google Colab (`notebooks/00_presentacion.ipynb`, sección 13) y ejecutado sin conexión en una app Android beta. Entrega y sustentación: **viernes 11 de diciembre de 2026**.

- Propuesta y alcance: [docs/informe/proyecto.pdf](docs/informe/proyecto.pdf) (fuente en `docs/informe/proyecto.tex`).
- Qué hace cada quien, paso a paso: [GUIA.md](GUIA.md).
- Estado actual y pendientes: [docs/ESTADO.md](docs/ESTADO.md).
- Resultados de experimentos: [docs/EXPERIMENTOS.md](docs/EXPERIMENTOS.md).
- Decisiones del grupo: [docs/DECISIONES.md](docs/DECISIONES.md).
- Visión de producto: [ROADMAP.md](ROADMAP.md).

## 2. Antes de hacer cualquier cosa

1. `git pull --rebase` para traer lo último de `main`.
2. Identifica a quién estás ayudando (pregúntale si no es obvio, o usa `git config user.name` y la tabla de abajo). Cada integrante tiene un rol y una bitácora.
3. Lee, en este orden: este archivo, `docs/ESTADO.md`, las últimas entradas de la bitácora de esa persona (`docs/bitacora/<persona>.md`) y su sección en `GUIA.md`. Si la tarea toca el trabajo de otro rol, lee también la bitácora de ese rol.
4. Revisa `git log --oneline -20` para ver qué cambió desde la última sesión.

| Integrante | GitHub | Rol | Bitácora |
| --- | --- | --- | --- |
| Tomás Rocha Castaño | `Rocha212` | Datos | `docs/bitacora/tomas.md` |
| Juan Pablo Ocampo Santana | `Ocampo2004` | Modelado | `docs/bitacora/juan-pablo.md` |
| George Lee Yucra Castro | `gyucra-prog` | Exportación y nube | `docs/bitacora/lee.md` |
| Juan Manuel Díaz Gómez | `Juanma0247` | Móvil y documentación | `docs/bitacora/juanma.md` |

## 3. Flujo de trabajo con git

- Todos trabajan directamente en `main`, sin ramas ni pull requests (decisión del grupo para no frenar el trabajo). No hay reglas de protección.
- Commits pequeños y frecuentes. Mensaje en español con el rol entre corchetes: `[datos] particiones agrupadas por hoja`, `[modelado] E1 terminado`, `[export] benchmark fp32 vs int8`, `[movil] pantalla de resultados`, `[docs] guía actualizada`.
- Antes de cada push: `git pull --rebase`. Si hay conflicto, resuélvelo conservando el trabajo de ambos; nunca uses `git push --force` ni reescribas historia ya publicada.
- Al final de cada sesión de trabajo: commit y push. Nada importante debe quedar solo en un computador o en un Colab.
- No subas: `data/`, `models/checkpoints/`, `.venv/`, credenciales ni tokens (Hugging Face, Kaggle, GitHub). Archivos de más de 50 MB tampoco: los modelos finales caben en `models/release/` (un MobileNetV3 pesa unos 17 MB).

## 4. Registro obligatorio de cada sesión

Cada sesión de trabajo, por pequeña que sea, deja rastro. El agente lo hace antes del commit final:

1. **Bitácora personal** (`docs/bitacora/<persona>.md`): agrega una entrada **al inicio** de la sección "Entradas", con este formato:

   ```markdown
   ### 2026-12-02 · Título corto
   - Hecho: qué se hizo y por qué.
   - Archivos: rutas tocadas.
   - Resultados: números, enlaces, figuras (si hay).
   - Problemas: qué falló o quedó raro.
   - Siguiente: qué sigue y si alguien más depende de eso.
   ```

2. **Estado global** (`docs/ESTADO.md`): marca las tareas terminadas, actualiza "En curso" de esa persona y la fecha de "Última actualización". Si algo bloquea a otro rol, escríbelo en "Bloqueos".
3. **Resultados** (`docs/EXPERIMENTOS.md`): toda métrica nueva (entrenamiento, prueba, benchmark) va a la tabla con fecha, comando y ruta del checkpoint.
4. **Decisiones** (`docs/DECISIONES.md`): si se cambia algo que afecta a los demás (contratos de la sección 5, arquitectura final, versión de librerías), se anota con fecha, quién decidió y por qué.
5. **README.md**: si cambia el estado del proyecto, un resultado principal o un enlace (Colab, dataset, APK), se actualiza la sección correspondiente.
6. **Presentación y Colab al día con cada actualización del repositorio.** Antes del commit final de **cualquier** cambio (código, resultados, modelos, app, pruebas en celulares, datos, documentación, decisiones), el agente revisa si ese cambio debe aparecer en las diapositivas (`docs/presentacion/presentacion.tex`) y en el notebook de presentación (`notebooks/00_presentacion.ipynb`), y decide **cómo** con cuidado:
   - **Qué entra:** todo lo que cambie un número, una conclusión, una limitación o algo que se muestre en la sustentación. Ejemplos: una métrica o experimento nuevo, un modelo distinto en la app, una prueba en otro celular, un enlace nuevo. Los cambios internos (refactor, arreglos de ortografía, notas de bitácora) normalmente no entran; si se decide no llevarlo, se dice por qué en la bitácora.
   - **Dónde entra en las diapositivas:** si responde a uno de los 8 puntos obligatorios o cambia la conclusión, va a la diapositiva principal que corresponde (actualizar una tabla o un número existente antes que crear una diapositiva nueva). El detalle de respaldo va a un anexo. Una diapositiva nueva solo si el tema no cabe en ninguna; en ese caso se ajusta el cronograma de `docs/presentacion/GUION.md` quitando tiempo a otra parte, porque el total no pasa de 20 minutos.
   - **Dónde entra en el notebook 00:** en la sección de la etapa a la que pertenece y, si es un experimento, en la tabla de la sección 12. El notebook lee los datos de `reports/` (CSV o JSON) en vez de copiar números a mano; si el dato no está en un archivo, se crea uno con nombre estable en `reports/`.
   - **Cómo se cierra:** recompilar `presentacion.pdf` (`pdflatex presentacion.tex` dos veces) y revisar la diapositiva tocada como imagen para comprobar que nada se sale del marco; volver a ejecutar el notebook 00 completo para guardar las salidas. En Windows no uses `jupyter execute --inplace`, porque daña los acentos; ejecútalo con `nbclient` leyendo y escribiendo en UTF-8. Si el cambio toca el informe, también `docs/informe/proyecto.tex` y su PDF.
   - Ejemplo: una prueba en un celular nuevo va a `reports/dispositivos/` y a `latencias.csv`, a la tabla de la diapositiva de la app, al anexo G de capturas, a la tabla de latencias del informe y a la sección 11 del notebook 00 (que lee el CSV). Ver `reports/dispositivos/README.md`.

Cada persona escribe solo en su bitácora; los archivos compartidos (`ESTADO.md`, `EXPERIMENTOS.md`) se editan con cambios mínimos para evitar conflictos.

## 5. Contratos que no se rompen sin acuerdo del grupo

Estos puntos conectan el trabajo de los cuatro roles. Cambiarlos rompe el trabajo de otro. Si hace falta, se propone en `docs/DECISIONES.md` y se avisa al grupo.

1. **Particiones fijas**: `splits/{train,valid,test}.csv`, generadas con `python -m src.data --make-splits` (semilla 42, 70/15/15 estratificado y agrupado por hoja). Regenerarlas invalida todas las métricas.
2. **Orden de clases**: `labels/classes.json` (campo `index`) es el orden de salida del modelo. El notebook de presentación, `space/app.py` y la app leen este mismo archivo.
3. **Preprocesamiento**: redimensionar el lado corto a 256, recorte central de 224, RGB en [0, 1], tensor `1x3x224x224`. La normalización de ImageNet va **dentro** del modelo (`src/models.py`, capa `Normalize`). El mismo preprocesamiento está en `src/data.py` (`eval_transform`), `space/app.py` (`preprocess`) y `android/.../LeafClassifier.kt` (`toChwFloats`): si cambias uno, cambias los tres.
4. **Salida del modelo**: logits de 38 clases (el softmax se aplica fuera).
5. **Versión de ExecuTorch**: `executorch==1.5.1` en Python y `org.pytorch:executorch-android:1.5.1` en la app. Un `.pte` exportado con otra versión puede no cargar en el celular.
6. **Nombres de archivos de modelo**: `models/checkpoints/<experimento>/best.pt` (entrenamiento), `models/release/<experimento>.pt`, `<experimento>_fp32.pte`, `<experimento>_int8.pte` (exportación) y `models/release/android.pte` (el que empaqueta la app).

## 6. Convenciones de código

- Código, variables, funciones y comentarios en **inglés**. Documentación, notebooks (texto), commits y mensajes al usuario en **español**.
- Indentación de 2 espacios en Python, Kotlin y JSON.
- Comentarios solo cuando la lógica no es obvia; los módulos tienen un docstring con su uso por línea de comandos.
- En `src/` se usa `log()` de `src/utils.py` en vez de `print`.
- Los scripts se ejecutan como módulos desde la raíz: `python -m src.train ...`. La lógica vive en `src/`; los notebooks solo la llaman (no copiar código de `src/` dentro de un notebook).
- Toda figura o tabla que vaya a la presentación se guarda en `reports/` con un nombre estable.
- Nada de rutas absolutas de un computador en el código; usa `src/config.py` (la carpeta de datos se puede cambiar con la variable de entorno `PDX_DATA_DIR`).

## 7. Qué hacer si algo está roto

- Si un cambio de otro integrante rompe algo, no lo reviertas en silencio: arréglalo con un commit nuevo y anótalo en tu bitácora y en "Bloqueos" de `docs/ESTADO.md`, mencionando a quién afecta.
- Si no sabes si una acción afecta a otros (borrar archivos, cambiar contratos, reentrenar el modelo final), pregunta al integrante antes de hacerla.

## 8. Mapa del repositorio

```
README.md            Qué es, estado, resultados y cómo reproducir
GUIA.md              Tareas paso a paso por integrante
ROADMAP.md           Proyección del producto después del curso
AGENTS.md            Este archivo (CLAUDE.md redirige aquí)
requirements*.txt    Dependencias (entrenamiento / exportación y Space)
labels/classes.json  38 clases con nombre en español, agente causal y recomendación
splits/              Particiones fijas (CSV)
src/                 Todo el código Python (datos, modelos, entrenamiento, evaluación, exportación)
notebooks/           00 presentación de todo el proyecto y demostración en vivo (sección 13); notebooks de Colab por rol (01 datos, 02 entrenamiento, 03 exportación)
space/               App de Gradio (validada en local; el Space se descartó, ver docs/DECISIONES.md)
android/             App Android en Kotlin + Compose con executorch-android
models/release/      Modelos publicados (.pt y .pte)
reports/             Figuras, métricas y benchmarks para la presentación; capturas de la app por celular en reports/dispositivos/
docs/                Informe LaTeX, estado, experimentos, decisiones, bitácoras, guion de la presentación
```

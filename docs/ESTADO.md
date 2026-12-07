# Estado del proyecto

**Última actualización:** 2026-12-08, Lee.
**Entrega y sustentación:** viernes 11 de diciembre de 2026 (faltan 3 días).

Tablero compartido. Cada quien marca sus tareas y actualiza su línea de "En curso" al final de la sesión (ver `AGENTS.md`, sección 4). El detalle de cada tarea está en `GUIA.md`.

## Entregables del profesor

| Entregable | Responsable | Estado |
| --- | --- | --- |
| a) Modelo entrenado con curvas train/valid | Juan Pablo | 🟡 Línea base en CPU: F1 prueba 0,914; falta E1 en GPU |
| b) Justificación de arquitectura, pérdida y métrica | Juan Pablo | 🟡 Argumentos escritos (informe); faltan números de E2 y E3 |
| c) Rendimiento en prueba | Juan Pablo | 🟡 Script listo y probado con la línea base |
| d) Modelo exportado con ExecuTorch | Lee | 🟡 E1 FP32 e INT8 Q03 exportados; benchmark TEST y Tabla 4 publicados. Modelos definitivos incorporados localmente y validados en Windows; commit y entrega formal pendientes |
| e) Hugging Face Space | Lee | 🔴 Static Space creado: [GL33/diagnostico-cultivos-proyecto](https://huggingface.co/spaces/GL33/diagnostico-cultivos-proyecto); FP32 E1 seleccionado; inferencia online pendiente por HTTP 402 |
| f) Repositorio con README | Juanma | 🟢 Estructura y documentación iniciales |
| g) Presentación | Juanma (todos) | 🟡 Guion en `docs/presentacion/GUION.md`; notebook `notebooks/00_presentacion.ipynb` con todas las etapas (se actualiza con E1) |

Leyenda: ⚪ sin empezar · 🟡 en curso · 🟢 listo · 🔴 bloqueado.

## Valor agregado

| Tarea | Responsable | Estado |
| --- | --- | --- |
| App Android beta sin conexión | Juanma | 🟢 Release 0.1.0-beta con la línea base: APK en GitHub Releases y página de descarga en juanma.cc/projects/built/diagnostico-cultivos; falta actualizarla con E1 |
| E4: sesgo de fondo | Tomás + Juan Pablo | 🟡 Segmentación clásica mejorada (IoU 0,72→0,88 vs oficial, ver bitácora Tomás); falta que Juan Pablo entrene con `--segmented` |
| E5: PlantDoc | Tomás + Juan Pablo | 🟡 Descargado y mapeo verificado (test: 236 img, 27/38 clases); falta que Juan Pablo evalúe E1 con `--checkpoint` |
| E6: cuantización INT8 | Lee | 🟢 Q03 seleccionado: calibracion balanceada de 512 imagenes, 38/38 clases; F1 macro TEST 0,992439; 4,34 MiB; 8,56 ms; 6/6 criterios experimentales cumplidos |
| Dataset de prueba en Hugging Face | Tomás | 🟢 Publicado: [Rocha21214/plantvillage-test-grupo4](https://huggingface.co/datasets/Rocha21214/plantvillage-test-grupo4) (8.148 imágenes) |

## En curso

- **Tomás:** particiones, dedup, EDA, segmentación E4, PlantDoc E5 y dataset de prueba en Hugging Face listos. Solo quedan las diapositivas de datos (punto 3 de la presentación).
- **Juan Pablo:** correr E1 en Colab (`notebooks/02_entrenamiento.ipynb`).
- **Lee:** exportación definitiva E1 y benchmark TEST completados; benchmark y Tabla 4 publicados. INT8 Q03 incorporado como `android.pte` y validado funcionalmente en Windows (432 inferencias, 19/19 criterios). Pendiente publicar los modelos y evidencias funcionales, formalizar la entrega a Juanma, resolver la inferencia online, validar la demo y preparar la diapositiva del punto 7.
- **Juanma:** probar diagnósticos en el celular con hojas reales; mantener la documentación.

## Bloqueos

- **Lee (nube):** la creacion del Space Gradio CPU Basic devolvio HTTP 402 por restriccion de suscripcion PRO. El Static Space sigue disponible, pero no ejecuta directamente ExecuTorch. Pendiente resolver la inferencia online con FP32 E1 sin contratar servicios de pago. Afecta al entregable e) y a la demostracion online.

## Hecho

- 2026-12-08: modelos definitivos E1 incorporados localmente; `android.pte` idéntico a INT8 Q03; validación funcional Windows aprobada (432 inferencias, 16.416 logits, 19/19 criterios); 25 evidencias y metadatos definitivos verificados (Lee).

- 2026-12-07: exportacion definitiva E1 FP32 e INT8; comparacion Q02/Q03 sobre 8147 imagenes VALID; seleccion de Q03; benchmark completo sobre 8148 imagenes TEST; Tabla 4 y 59 evidencias verificadas e incorporadas localmente (Lee).

- 2026-12-03: entornos Windows y Google Colab validados, integridad SHA-256 de los modelos comprobada, ejecución de los tres archivos PTE verificada, aplicación Gradio probada localmente y Static Space creado en Hugging Face (Lee).
- 2026-12-01: repositorio estructurado, PlantVillage descargado, particiones agrupadas por hoja, línea base entrenada y exportada, app Android compilando, documentación e informe LaTeX iniciales (Juanma).

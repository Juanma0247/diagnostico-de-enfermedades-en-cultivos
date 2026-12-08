# Estado del proyecto

**Última actualización:** 2026-12-08, Juanma.
**Entrega y sustentación:** viernes 11 de diciembre de 2026 (faltan 3 días).

Tablero compartido. Cada quien marca sus tareas y actualiza su línea de "En curso" al final de la sesión (ver `AGENTS.md`, sección 4). El detalle de cada tarea está en `GUIA.md`.

## Entregables del profesor

| Entregable | Responsable | Estado |
| --- | --- | --- |
| a) Modelo entrenado con curvas train/valid | Juan Pablo | 🟢 E1 (MobileNetV3-Large + CE smoothing) en Colab GPU: F1 valid 0,9963; curvas en `reports/metrics/e1_mnv3_ce/` |
| b) Justificación de arquitectura, pérdida y métrica | Juan Pablo | 🟢 E2 y E3 terminados (`reports/comparacion_E1_E3/`); E1 gana en arquitectura y pérdida. Falta solo evaluar `e2_mnv2_ce` en prueba |
| c) Rendimiento en prueba | Juan Pablo | 🟢 E1: F1-macro 0,9963, exactitud 0,9978, top-3 1,000 (8.148 imágenes, 18 errores) |
| d) Modelo exportado con ExecuTorch | Lee | 🟢 E1 FP32 e INT8 Q03 exportados, validados en Windows y publicados en GitHub; benchmark TEST y Tabla 4 disponibles; 35/35 archivos verificados remotamente; modelo Android entregado y recibido por Juanma |
| e) Hugging Face Space | Lee | 🔴 Static Space creado: [GL33/diagnostico-cultivos-proyecto](https://huggingface.co/spaces/GL33/diagnostico-cultivos-proyecto); FP32 E1 seleccionado; inferencia online pendiente por HTTP 402 |
| f) Repositorio con README | Juanma | 🟢 Estructura y documentación iniciales |
| g) Presentación | Juanma (todos) | 🟡 Guion en `docs/presentacion/GUION.md`; notebook `notebooks/00_presentacion.ipynb` ejecutado con E1, comparación E1-E3 y benchmark Q03; faltan las diapositivas |

Leyenda: ⚪ sin empezar · 🟡 en curso · 🟢 listo · 🔴 bloqueado.

## Valor agregado

| Tarea | Responsable | Estado |
| --- | --- | --- |
| App Android beta sin conexión | Juanma | 🟢 Release 0.2.0-beta con E1 INT8 Q03 (APK de 31 MB) en GitHub Releases; falta probarla en el celular y medir la latencia |
| E4: sesgo de fondo | Tomás + Juan Pablo | 🟡 Segmentación clásica mejorada (IoU 0,72→0,88 vs oficial, ver bitácora Tomás); falta que Juan Pablo entrene con `--segmented` |
| E5: PlantDoc | Tomás + Juan Pablo | 🟡 Descargado y mapeo verificado (test: 236 img, 27/38 clases); falta que Juan Pablo evalúe E1 con `--checkpoint` |
| E6: cuantización INT8 | Lee | 🟢 Q03 seleccionado: calibracion balanceada de 512 imagenes, 38/38 clases; F1 macro TEST 0,992439; 4,34 MiB; 8,56 ms; 6/6 criterios experimentales cumplidos |
| Dataset de prueba en Hugging Face | Tomás | 🟢 Publicado: [Rocha21214/plantvillage-test-grupo4](https://huggingface.co/datasets/Rocha21214/plantvillage-test-grupo4) (8.148 imágenes) |

## En curso

- **Tomás:** particiones, dedup, EDA, segmentación E4, PlantDoc E5 y dataset de prueba en Hugging Face listos. Solo quedan las diapositivas de datos (punto 3 de la presentación).
- **Juan Pablo:** E1, E2 y E3 terminados. Pendiente: evaluar `e2_mnv2_ce` en prueba (`python -m src.run_fast src.evaluate --checkpoint <Drive>/e2_mnv2_ce/best.pt`), E4 (`--segmented`) si da el tiempo, y las diapositivas de los puntos 4 a 6. E5 ya se puede correr sin su Drive: `python -m src.plantdoc --checkpoint models/release/e1_mnv3_ce.pt`.
- **Lee:** exportación definitiva E1, benchmark TEST, validación funcional Windows, publicación y verificación remota completados. LEE-05: modelo `android.pte` INT8 Q03 entregado y recibido por Juanma. Pendiente resolver el despliegue online (LEE-02), validar la demo (LEE-06) y preparar la diapositiva del punto 7 (LEE-07).
- **Juanma:** instalar la 0.2.0-beta en el S23 Ultra, probar con hojas reales y anotar la latencia en `docs/EXPERIMENTOS.md`; actualizar la página de juanma.cc; integrar las diapositivas.

## Bloqueos

- **Lee (nube):** la creacion del Space Gradio CPU Basic devolvio HTTP 402 por restriccion de suscripcion PRO. El Static Space sigue disponible, pero no ejecuta directamente ExecuTorch. Pendiente resolver la inferencia online con FP32 E1 sin contratar servicios de pago. Afecta al entregable e) y a la demostracion online.

## Hecho

- 2026-12-08: app Android 0.2.0-beta con E1 INT8 Q03 (`android.pte` de Lee, SHA-256 verificado dentro del APK), caché del modelo que se renueva en cada instalación y redimensionado en dos pasos como el de PIL. Notebook de entrenamiento ejecutable desde el repositorio (`src/run_fast.py`), botón de Colab en los cuatro notebooks, notebook 03 con la exportación Q03, tabla E1-E3 corregida, notebook de presentación e informe actualizados con E1 (Juanma).

- 2026-12-08: entorno independiente Windows CPU para Gradio E1 FP32 consolidado (W67.6.4.5.7).
  83 dependencias bloqueadas, 116 inferencias automatizadas, 4408 logits verificados y 30/30 controles de Gradio.
  Evidencias: [W67](../reports/validation/W67/README.md).
  LEE-02 permanece en curso: inferencia publica pendiente por la restriccion HTTP 402 encontrada en Hugging Face (Lee).


- 2026-12-08: publicación de modelos definitivos E1 y evidencias funcionales en el commit `114c4a74161f501724f6a848f5c9689fcbf9afbe`; verificación independiente desde GitHub de 35/35 archivos, sin diferencias SHA-256. Entrega y recepción de `android.pte` INT8 Q03 confirmadas. LEE-05 completado; actualización del APK y validación física Android pendientes (Lee).

- 2026-12-08: modelos definitivos E1 incorporados localmente; `android.pte` idéntico a INT8 Q03; validación funcional Windows aprobada (432 inferencias, 16.416 logits, 19/19 criterios); 25 evidencias y metadatos definitivos verificados (Lee).

- 2026-12-07: exportacion definitiva E1 FP32 e INT8; comparacion Q02/Q03 sobre 8147 imagenes VALID; seleccion de Q03; benchmark completo sobre 8148 imagenes TEST; Tabla 4 y 59 evidencias verificadas e incorporadas localmente (Lee).

- 2026-12-03: entornos Windows y Google Colab validados, integridad SHA-256 de los modelos comprobada, ejecución de los tres archivos PTE verificada, aplicación Gradio probada localmente y Static Space creado en Hugging Face (Lee).
- 2026-12-01: repositorio estructurado, PlantVillage descargado, particiones agrupadas por hoja, línea base entrenada y exportada, app Android compilando, documentación e informe LaTeX iniciales (Juanma).

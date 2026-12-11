# Estado del proyecto

**Última actualización:** 2026-12-11, Juanma.
**Entrega y sustentación:** viernes 11 de diciembre de 2026 (falta 1 día).

Tablero compartido. Cada quien marca sus tareas y actualiza su línea de "En curso" al final de la sesión (ver `AGENTS.md`, sección 4). El detalle de cada tarea está en `GUIA.md`.

## Entregables del profesor

| Entregable | Responsable | Estado |
| --- | --- | --- |
| a) Modelo entrenado con curvas train/valid | Juan Pablo | 🟢 E1 (MobileNetV3-Large + CE smoothing) en Colab GPU: F1 valid 0,9963; curvas en `reports/metrics/e1_mnv3_ce/` |
| b) Justificación de arquitectura, pérdida y métrica | Juan Pablo | 🟢 E2 y E3 terminados (`reports/comparacion_E1_E3/`); E1 gana en arquitectura y pérdida (MobileNetV2 0,9941 y ResNet-18 0,9957 en prueba) |
| c) Rendimiento en prueba | Juan Pablo | 🟢 E1: F1-macro 0,9963, exactitud 0,9978, top-3 1,000 (8.148 imágenes, 18 errores) |
| d) Modelo exportado con ExecuTorch | Lee | 🟢 E1 FP32 e INT8 Q03 exportados, validados en Windows y publicados en GitHub; benchmark TEST y Tabla 4 disponibles; 35/35 archivos verificados remotamente; modelo Android entregado y recibido por Juanma |
| e) Demostración del modelo | Juanma y Lee | 🟢 En Google Colab: sección 13 de `notebooks/00_presentacion.ipynb` (imagen de prueba al azar, por número, lote de 10 o foto propia, con `android.pte`). El Space de Hugging Face se descartó por el HTTP 402 |
| f) Repositorio con README | Juanma | 🟢 Estructura y documentación iniciales |
| g) Presentación | Juanma (todos) | 🟢 Diapositivas en Beamer: `docs/presentacion/presentacion.pdf` (18 + 7 anexos; E4 y E5 en la diapositiva 11; velocidad en celulares en la diapositiva 15 y el anexo G); cronograma de 20 min, quién dice qué y protocolo de la demo en `docs/presentacion/GUION.md`. Falta el ensayo del 10 de diciembre |

Leyenda: ⚪ sin empezar · 🟡 en curso · 🟢 listo · 🔴 bloqueado.

## Valor agregado

| Tarea | Responsable | Estado |
| --- | --- | --- |
| App Android beta sin conexión | Juanma | 🟢 Release 0.2.0-beta con E1 INT8 Q03 (APK de 31 MB) en GitHub Releases y juanma.cc; probada en el S23 Ultra (3,6 ms por foto), en un Redmi 12 de 4 GB (101 ms), en un Redmi 10 de 4 GB (136 ms) y en un Moto e13 de 2 GB de RAM (303 ms); capturas en `reports/dispositivos/`; diagnostica bien fotos de internet de las 38 clases |
| E4: sesgo de fondo | Tomás + Juan Pablo | 🟢 E1 evaluado sin reentrenar en la prueba con fondo eliminado: F1 0,9963 → **0,7925** (Juanma). Opcional: reentrenar con `--segmented` (ya funciona, se corrigió el bug de rutas) |
| E5: PlantDoc | Tomás + Juan Pablo | 🟢 E1 en 236 fotos de campo: exactitud **34,8 %**, F1 0,23, top-3 56 % (Juanma) |
| E6: cuantización INT8 | Lee | 🟢 Q03 seleccionado: calibracion balanceada de 512 imagenes, 38/38 clases; F1 macro TEST 0,992439; 4,34 MiB; 8,56 ms; 6/6 criterios experimentales cumplidos |
| Dataset de prueba en Hugging Face | Tomás | 🟢 Publicado: [Rocha21214/plantvillage-test-grupo4](https://huggingface.co/datasets/Rocha21214/plantvillage-test-grupo4) (8.148 imágenes) |

## En curso

- **Tomás:** particiones, dedup, EDA, segmentación E4, PlantDoc E5 y dataset de prueba en Hugging Face listos. Solo quedan las diapositivas de datos (punto 3 de la presentación).
- **Juan Pablo:** E1, E2 y E3 terminados; E4 (sin reentrenar) y E5 los corrió Juanma con E1 (ver `docs/EXPERIMENTOS.md`). Pendiente: revisar las diapositivas de los puntos 4 a 6, incluida la nueva diapositiva 11 (E4 y E5, 1 minuto); reentrenar E4 con `--segmented` solo si sobra tiempo.
- **Lee:** exportación definitiva E1, benchmark TEST, validación funcional Windows, publicación y verificación remota completados. LEE-05: modelo `android.pte` INT8 Q03 entregado y recibido por Juanma. El despliegue online (LEE-02) pasa a la demostración en Colab (sección 13 del notebook 00), ya lista. Pendiente: probarla desde otro computador (LEE-06) y la diapositiva del punto 7 (LEE-07).
- **Juanma:** app probada en cuatro celulares (S23 Ultra, Redmi 12, Redmi 10 y Moto e13), diapositivas y guion listos. Pendiente: probar la demostración en Colab real y coordinar el ensayo del 10 de diciembre. Cada integrante revisa los números de sus diapositivas.

## Bloqueos

- Ninguno. El bloqueo del Space (HTTP 402) se resolvió cambiando la demostración a Google Colab (ver `docs/DECISIONES.md`, 2026-12-08).

## Hecho

- 2026-12-11: curvas de E1 más grandes y legibles en la diapositiva 9 (Juanma).
- 2026-12-11: iconos sutiles de la app junto a los párrafos de la diapositiva 2 (Juanma).
- 2026-12-11: diapositivas sin palabras cortadas con guion (Juanma).
- 2026-12-11: portada de las diapositivas con el logo de la UNAL y el icono de la app, sin fecha (Juanma).
- 2026-12-11: diapositivas sin etiquetas "[Obligatorio N]" ni pie de página (Juanma).
- 2026-12-11: figuras de la presentación con la paleta azul y fuente de `juanma.py` (cargada al inicio del notebook 00), clases en español en figuras y tablas, diapositivas en azul y sin tiempos en las etiquetas de expositor (Juanma).
- 2026-12-11: latencia del Moto e13 fijada en 303 ms (la de la captura) en lugar de "unos 300", en diapositivas, guion, informe, notebook 00, CSV y tablas (Juanma).
- 2026-12-10: app probada en un Xiaomi Redmi 10 de 4 GB (136 ms por foto) y quitadas las etiquetas de gama de los celulares en tablas, CSV, diapositivas, informe y notebook 00 (Juanma).
- 2026-12-08: pruebas en celulares enfocadas en velocidad (`reports/dispositivos/latencias.csv`), anexo G con la captura de cada celular y sección "Velocidad en cada celular" en el notebook 00; regla 6 de `AGENTS.md` ampliada a toda actualización del repositorio (Juanma).
- 2026-12-08: capturas de la app por celular en `reports/dispositivos/` (S23 Ultra, Redmi 12 y Moto e13); Redmi 12 de 4 GB: 101 ms por foto, anotado en la presentación, el informe y el notebook 00 (Juanma).
- 2026-12-08: E4 y E5 llevados a la presentación (diapositiva 11 y anexo F), al notebook 00, al informe y al README; regla nueva en `AGENTS.md` (sección 4, punto 6): todo cambio relevante va también al Colab de presentación y a las diapositivas (Juanma).
- 2026-12-08: E4 sin reentrenar (E1 en prueba segmentada: F1 0,7925) y E5 (E1 en PlantDoc: exactitud 34,8 %). Corregido el bug de rutas de `raw/segmented` (1.196 imágenes no se encontraban) con `to_segmented` en `src/data.py` (Juanma).
- 2026-12-08: diapositivas de la sustentación en LaTeX Beamer con figuras de `reports/`, cronograma de 20 minutos por expositor y protocolo de la demostración. App probada en un Moto e13 (2 GB, 303 ms) y con fotos de internet (Juanma).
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

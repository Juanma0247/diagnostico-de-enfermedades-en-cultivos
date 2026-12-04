# Estado del proyecto

**Última actualización:** 2026-12-03, Lee.
**Entrega y sustentación:** viernes 11 de diciembre de 2026 (faltan 9 días).

Tablero compartido. Cada quien marca sus tareas y actualiza su línea de "En curso" al final de la sesión (ver `AGENTS.md`, sección 4). El detalle de cada tarea está en `GUIA.md`.

## Entregables del profesor

| Entregable | Responsable | Estado |
| --- | --- | --- |
| a) Modelo entrenado con curvas train/valid | Juan Pablo | 🟡 Línea base en CPU: F1 prueba 0,914; falta E1 en GPU |
| b) Justificación de arquitectura, pérdida y métrica | Juan Pablo | 🟡 Argumentos escritos (informe); faltan números de E2 y E3 |
| c) Rendimiento en prueba | Juan Pablo | 🟡 Script listo y probado con la línea base |
| d) Modelo exportado con ExecuTorch | Lee | 🟡 Línea base validada en Windows y Colab con ExecuTorch 1.5.1; FP32 2,7x más rápido que PyTorch en benchmark previo; INT8 pierde F1; falta exportación definitiva |
| e) Hugging Face Space | Lee | 🟡 Static Space creado: [GL33/diagnostico-cultivos-proyecto](https://huggingface.co/spaces/GL33/diagnostico-cultivos-proyecto); Gradio validado localmente; inferencia online pendiente |
| f) Repositorio con README | Juanma | 🟢 Estructura y documentación iniciales |
| g) Presentación | Juanma (todos) | 🟡 Guion en `docs/presentacion/GUION.md`; notebook `notebooks/00_presentacion.ipynb` con todas las etapas (se actualiza con E1) |

Leyenda: ⚪ sin empezar · 🟡 en curso · 🟢 listo · 🔴 bloqueado.

## Valor agregado

| Tarea | Responsable | Estado |
| --- | --- | --- |
| App Android beta sin conexión | Juanma | 🟢 Release 0.1.0-beta con la línea base: APK en GitHub Releases y página de descarga en juanma.cc/projects/built/diagnostico-cultivos; falta actualizarla con E1 |
| E4: sesgo de fondo | Tomás + Juan Pablo | 🟡 Segmentación clásica mejorada (IoU 0,72→0,88 vs oficial, ver bitácora Tomás); falta que Juan Pablo entrene con `--segmented` |
| E5: PlantDoc | Tomás + Juan Pablo | 🟡 Descargado y mapeo verificado (test: 236 img, 27/38 clases); falta que Juan Pablo evalúe E1 con `--checkpoint` |
| E6: cuantización INT8 | Lee | 🟡 Línea base validada en Windows y Colab; reducción de tamaño del 73,24 % frente a FP32; pendiente mejorar calibración y evaluar F1 |
| Dataset de prueba en Hugging Face | Tomás | 🟢 Publicado: [Rocha21214/plantvillage-test-grupo4](https://huggingface.co/datasets/Rocha21214/plantvillage-test-grupo4) (8.148 imágenes) |

## En curso

- **Tomás:** particiones, dedup, EDA, segmentación E4, PlantDoc E5 y dataset de prueba en Hugging Face listos. Solo quedan las diapositivas de datos (punto 3 de la presentación).
- **Juan Pablo:** correr E1 en Colab (`notebooks/02_entrenamiento.ipynb`).
- **Lee:** entornos Windows y Colab validados; cuenta y Static Space de Hugging Face creados. Evaluar alternativa gratuita para inferencia online, mejorar calibración INT8 y preparar exportación definitiva cuando esté disponible E1.
- **Juanma:** probar diagnósticos en el celular con hojas reales; mantener la documentación.

## Bloqueos

- **Lee (nube):** la creación de un Space Gradio con CPU Basic devolvió HTTP 402 por restricción de suscripción PRO. El Static Space está disponible como espacio de trabajo, pero no ejecuta directamente ExecuTorch. Pendiente resolver la inferencia online sin contratar servicios de pago. Afecta al entregable e) y a la demostración online.

## Hecho

- 2026-12-03: entornos Windows y Google Colab validados, integridad SHA-256 de los modelos comprobada, ejecución de los tres archivos PTE verificada, aplicación Gradio probada localmente y Static Space creado en Hugging Face (Lee).
- 2026-12-01: repositorio estructurado, PlantVillage descargado, particiones agrupadas por hoja, línea base entrenada y exportada, app Android compilando, documentación e informe LaTeX iniciales (Juanma).

# Estado del proyecto

**Última actualización:** 2026-12-03, Juanma.
**Entrega y sustentación:** viernes 11 de diciembre de 2026 (faltan 9 días).

Tablero compartido. Cada quien marca sus tareas y actualiza su línea de "En curso" al final de la sesión (ver `AGENTS.md`, sección 4). El detalle de cada tarea está en `GUIA.md`.

## Entregables del profesor

| Entregable | Responsable | Estado |
| --- | --- | --- |
| a) Modelo entrenado con curvas train/valid | Juan Pablo | 🟡 Línea base en CPU: F1 prueba 0,914; falta E1 en GPU |
| b) Justificación de arquitectura, pérdida y métrica | Juan Pablo | 🟡 Argumentos escritos (informe); faltan números de E2 y E3 |
| c) Rendimiento en prueba | Juan Pablo | 🟡 Script listo y probado con la línea base |
| d) Modelo exportado con ExecuTorch | Lee | 🟡 Línea base exportada y medida: FP32 2,7x más rápido que PyTorch; INT8 pierde F1 |
| e) Hugging Face Space | Lee | 🟡 App lista y probada en local; falta publicarla |
| f) Repositorio con README | Juanma | 🟢 Estructura y documentación iniciales |
| g) Presentación | Juanma (todos) | 🟡 Guion en `docs/presentacion/GUION.md`; notebook `notebooks/00_presentacion.ipynb` con todas las etapas (se actualiza con E1) |

Leyenda: ⚪ sin empezar · 🟡 en curso · 🟢 listo · 🔴 bloqueado.

## Valor agregado

| Tarea | Responsable | Estado |
| --- | --- | --- |
| App Android beta sin conexión | Juanma | 🟡 Línea base FP32 instalada y abriendo en un S23 Ultra (Android 17); falta probar diagnósticos con fotos reales |
| E4: sesgo de fondo | Tomás + Juan Pablo | 🟡 Segmentación clásica mejorada (IoU 0,72→0,88 vs oficial, ver bitácora Tomás); falta que Juan Pablo entrene con `--segmented` |
| E5: PlantDoc | Tomás + Juan Pablo | 🟡 Descargado y mapeo verificado (test: 236 img, 27/38 clases); falta que Juan Pablo evalúe E1 con `--checkpoint` |
| E6: cuantización INT8 | Lee | 🟡 Probada con la línea base |
| Dataset de prueba en Hugging Face | Tomás | 🟢 Publicado: [Rocha21214/plantvillage-test-grupo4](https://huggingface.co/datasets/Rocha21214/plantvillage-test-grupo4) (8.148 imágenes) |

## En curso

- **Tomás:** particiones, dedup, EDA, segmentación E4, PlantDoc E5 y dataset de prueba en Hugging Face listos. Solo quedan las diapositivas de datos (punto 3 de la presentación).
- **Juan Pablo:** correr E1 en Colab (`notebooks/02_entrenamiento.ipynb`).
- **Lee:** crear cuenta de Hugging Face y publicar el Space con la línea base; mejorar la calibración INT8.
- **Juanma:** probar diagnósticos en el celular con hojas reales; mantener la documentación.

## Bloqueos

_Ninguno._

## Hecho

- 2026-12-01: repositorio estructurado, PlantVillage descargado, particiones agrupadas por hoja, línea base entrenada y exportada, app Android compilando, documentación e informe LaTeX iniciales (Juanma).

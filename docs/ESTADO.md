# Estado del proyecto

**Última actualización:** 2026-12-01, Juanma.
**Entrega y sustentación:** viernes 11 de diciembre de 2026 (faltan 10 días).

Tablero compartido. Cada quien marca sus tareas y actualiza su línea de "En curso" al final de la sesión (ver `AGENTS.md`, sección 4). El detalle de cada tarea está en `GUIA.md`.

## Entregables del profesor

| Entregable | Responsable | Estado |
| --- | --- | --- |
| a) Modelo entrenado con curvas train/valid | Juan Pablo | 🟡 Línea base en CPU lista; falta E1 en GPU |
| b) Justificación de arquitectura, pérdida y métrica | Juan Pablo | 🟡 Argumentos escritos (informe); faltan números de E2 y E3 |
| c) Rendimiento en prueba | Juan Pablo | 🟡 Script listo y probado con la línea base |
| d) Modelo exportado con ExecuTorch | Lee | 🟡 Línea base exportada (FP32 e INT8) |
| e) Hugging Face Space | Lee | 🟡 App lista y probada en local; falta publicarla |
| f) Repositorio con README | Juanma | 🟢 Estructura y documentación iniciales |
| g) Presentación | Juanma (todos) | ⚪ Guion en `docs/presentacion/GUION.md` |

Leyenda: ⚪ sin empezar · 🟡 en curso · 🟢 listo · 🔴 bloqueado.

## Valor agregado

| Tarea | Responsable | Estado |
| --- | --- | --- |
| App Android beta sin conexión | Juanma | 🟡 Compila y corre la línea base; falta probar en celulares |
| E4: sesgo de fondo | Tomás + Juan Pablo | ⚪ Código listo (`src/segment.py`, `--segmented`) |
| E5: PlantDoc | Tomás + Juan Pablo | ⚪ Código listo (`src/plantdoc.py`) |
| E6: cuantización INT8 | Lee | 🟡 Probada con la línea base |
| Dataset de prueba en Hugging Face | Tomás | ⚪ Script listo (`src/publish_test_set.py`) |

## En curso

- **Tomás:** revisar particiones y EDA (`notebooks/01_datos_eda.ipynb`).
- **Juan Pablo:** correr E1 en Colab (`notebooks/02_entrenamiento.ipynb`).
- **Lee:** crear cuenta de Hugging Face y publicar el Space con la línea base.
- **Juanma:** probar la app en un celular; mantener la documentación.

## Bloqueos

_Ninguno._

## Hecho

- 2026-12-01: repositorio estructurado, PlantVillage descargado, particiones agrupadas por hoja, línea base entrenada y exportada, app Android compilando, documentación e informe LaTeX iniciales (Juanma).

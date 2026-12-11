# Velocidad de la app en celulares

Cuánto tarda la app Android en analizar una foto en cada celular donde se probó. Todos los celulares usan el mismo modelo, así que **esta prueba solo mide velocidad**. Qué tan bien diagnostica se mide aparte, en las 8.148 imágenes de prueba (E1), sin fondo (E4) y en fotos de campo (E5); ver `docs/EXPERIMENTOS.md`.

La latencia es la que muestra la app ("Analizada en el teléfono en … ms"): solo `module.forward`, sin decodificar ni redimensionar la foto. La primera foto después de abrir la app tarda más, porque XNNPACK prepara los pesos; por eso conviene medir varias fotos y reportar la media.

## Resultados

Fuente única: [latencias.csv](latencias.csv). La leen el notebook 00 (sección 11) y la presentación (diapositiva de la app y anexo G).

| Celular | Procesador | RAM | App y modelo | Latencia por foto | Fotos medidas | Capturas |
| --- | --- | --- | --- | --- | --- | --- |
| Samsung Galaxy S23 Ultra (SM-S918B), Android 17 | Snapdragon 8 Gen 2 | 12 GB | 0.2.0-beta, E1 INT8 Q03 | **3,6 ms** de media (2 a 7; 19 la primera) | 7 | [samsung-galaxy-s23-ultra-12gb](samsung-galaxy-s23-ultra-12gb/) |
| Xiaomi Redmi 12 | Por confirmar | 4 GB | 0.2.0-beta, E1 INT8 Q03 | **101 ms** | 1 | [xiaomi-redmi-12-4gb](xiaomi-redmi-12-4gb/) |
| Xiaomi Redmi 10 | Por confirmar | 4 GB | 0.2.0-beta, E1 INT8 Q03 | **136 ms** | 1 | [xiaomi-redmi-10-4gb](xiaomi-redmi-10-4gb/) |
| Motorola Moto e13 | Unisoc T606 | 2 GB | 0.2.0-beta, E1 INT8 Q03 | **303 ms** (unos 300 de media) | 1 con captura | [motorola-moto-e13-2gb](motorola-moto-e13-2gb/) |

Referencia: la línea base FP32 en la app 0.1.0-beta tardaba 99 ms en el S23 Ultra (una foto).

## Cómo agregar un celular o una prueba

1. Carpeta por celular: `<marca>-<modelo>-<ram>gb`, en minúsculas y con guiones, por ejemplo `xiaomi-redmi-12-4gb`. Si el celular ya tiene carpeta, se usa la misma.
2. Capturas: `<fecha>_<descripción corta>_<n>-<qué muestra>.<ext>`, por ejemplo `2026-12-08_maiz-tizon-norte_2-resultado.png`. La captura que importa es la del resultado, donde se lee "Analizada en el teléfono en … ms". Si se miden varias fotos, se anotan todas las latencias y se reporta la media.
3. Agregar o actualizar la fila del celular en `latencias.csv` (latencia en ms con punto decimal, número de fotos medidas y la captura del resultado) y en la tabla de este archivo.
4. Anotar la latencia en `docs/EXPERIMENTOS.md` (sección "Latencia en celulares").
5. Llevarlo a la presentación (`AGENTS.md`, sección 4, punto 6): la fila en la tabla de la diapositiva de la app y en el anexo G de `docs/presentacion/presentacion.tex`, la tabla del informe (`docs/informe/proyecto.tex`) y el notebook 00, que lee el CSV y solo hay que volver a ejecutar. Recompilar los PDF.

Notas:
- Las capturas del S23 Ultra son copia de `reports/figures/app_diagnostico.png` y `app_diagnostico_2.png`, que usan la presentación y el notebook 00.
- Las capturas del Redmi 12 y del Redmi 10 llegaron por WhatsApp, que las recomprime; la latencia se lee bien.
- La tabla no clasifica los celulares por gama; se identifican por modelo, procesador y RAM.

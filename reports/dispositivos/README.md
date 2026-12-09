# Pruebas de la app en celulares

Capturas de la app Android tomadas en cada celular donde se probó. La latencia de cada prueba también va en `docs/EXPERIMENTOS.md`, sección "Latencia en celulares".

## Cómo agregar una prueba

1. Carpeta por celular: `<marca>-<modelo>-<ram>gb` en minúsculas y con guiones, por ejemplo `xiaomi-redmi-12-4gb`. Si el celular ya tiene carpeta, se usa la misma.
2. Nombre de cada captura: `<fecha>_<cultivo>-<diagnóstico>_<n>-<qué muestra>.<ext>`, por ejemplo `2026-12-08_maiz-tizon-norte_1-foto.png` y `..._2-resultado.png`. Una prueba suele tener dos capturas: la foto analizada (`1-foto`) y el resultado con la latencia (`2-resultado`).
3. Agregar una fila en la tabla de pruebas de este archivo y, si es un celular nuevo, otra en la tabla de celulares.
4. Anotar la latencia en `docs/EXPERIMENTOS.md` y, si cambia lo que se cuenta, en la diapositiva de la app y el notebook 00 (`AGENTS.md`, sección 4, punto 6).

La latencia es la que muestra la app ("Analizada en el teléfono en … ms"): solo `module.forward`, sin decodificar ni redimensionar la foto. La primera foto después de abrir la app tarda más, porque XNNPACK prepara los pesos.

## Celulares

| Carpeta | Celular | Gama | Procesador | RAM | Sistema |
| --- | --- | --- | --- | --- | --- |
| [samsung-galaxy-s23-ultra-12gb](samsung-galaxy-s23-ultra-12gb/) | Samsung Galaxy S23 Ultra (SM-S918B) | Alta | Snapdragon 8 Gen 2 | 12 GB | Android 17 |
| [xiaomi-redmi-12-4gb](xiaomi-redmi-12-4gb/) | Xiaomi Redmi 12 | Media-baja | Por confirmar | 4 GB | Por confirmar |
| [motorola-moto-e13-2gb](motorola-moto-e13-2gb/) | Motorola Moto e13 | Baja | Unisoc T606 | 2 GB | Por confirmar |

## Pruebas

Todas con la app 0.2.0-beta (modelo E1 INT8 Q03, `android.pte`).

| Fecha | Celular | Foto | Diagnóstico de la app | Confianza | Latencia | Capturas |
| --- | --- | --- | --- | --- | --- | --- |
| 2026-12-08 | Samsung S23 Ultra | Hoja de tomate de PlantVillage (álbum `PruebasCultivos`) | Tomate: mancha bacteriana | 85 % | 2 ms (3,6 ms de media en 7 fotos) | [foto](samsung-galaxy-s23-ultra-12gb/2026-12-08_tomate-mancha-bacteriana_1-foto.png), [resultado](samsung-galaxy-s23-ultra-12gb/2026-12-08_tomate-mancha-bacteriana_2-resultado.png) |
| 2026-12-08 | Xiaomi Redmi 12 | Hoja de manzano en el árbol, con fondo real (no es de PlantVillage) | Manzano: sarna del manzano | 14 % (la app avisa confianza baja) | 101 ms | [foto](xiaomi-redmi-12-4gb/2026-12-08_manzano-sarna_1-foto.jpeg), [resultado](xiaomi-redmi-12-4gb/2026-12-08_manzano-sarna_2-resultado.jpeg) |
| 2026-12-08 | Motorola Moto e13 | Hoja de maíz de cerca, con fondo real (no es de PlantVillage) | Maíz: tizón foliar del norte | 80 % | 303 ms | [foto](motorola-moto-e13-2gb/2026-12-08_maiz-tizon-norte_1-foto.png), [resultado](motorola-moto-e13-2gb/2026-12-08_maiz-tizon-norte_2-resultado.png) |

Notas:
- Las capturas del S23 Ultra son las mismas de `reports/figures/app_diagnostico.png` y `app_diagnostico_2.png`, que usan la presentación y el notebook 00 (por eso se conservan también allá).
- En el Redmi 12 la foto de campo, con varias hojas y fondo real, da una confianza muy baja (14 %, con la segunda opción en 12,6 %). Coincide con lo medido en PlantDoc (E5): fuera de fotos tipo laboratorio el modelo duda. La clase real de esa foto no se verificó.
- Las capturas del Redmi 12 llegaron por WhatsApp, que las recomprime; se ven bien, pero no tienen la resolución original.

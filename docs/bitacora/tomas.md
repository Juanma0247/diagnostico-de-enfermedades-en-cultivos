# Bitácora de Tomás Rocha Castaño

- GitHub: `Rocha212`
- Rol: **Datos**
- Responsabilidades: descarga, particiones, análisis exploratorio, casi duplicados, segmentación HSV (E4), PlantDoc (E5), dataset de prueba en Hugging Face.
- Tareas detalladas: [GUIA.md](../../GUIA.md).

Cada sesión de trabajo agrega una entrada **arriba** de la lista (la más reciente primero), con el formato de `AGENTS.md`, sección 4.

## Entradas

### 2026-12-02 · Revisión de particiones y casi duplicados (dedup corregido)
- Hecho: revisé las particiones y corregí `src/dedup.py`. El script original solo comparaba fotos cuyos primeros 16 bits del pHash coincidían (`h[:4]`) y solo dentro de la misma clase, así que podía reportar "0 duplicados" sin comparar de verdad. Lo reescribí para que compare **todos** los pares de cada clase con NumPy (distancia de Hamming fila por fila) usando un pHash de 256 bits (`--hash-size 16`), y agregué una segunda pasada que busca la misma foto con dos etiquetas distintas (ruido de etiqueta). Corrí también un barrido de umbrales.
- Archivos: `src/dedup.py`, `reports/eda/near_duplicates.csv`, `reports/eda/near_duplicates_summary.json`, `reports/eda/label_noise.csv`, `reports/eda/dedup_threshold_scan.csv`.
- Resultados:
  - Particiones correctas: 70,0 / 15,0 / 15,0 exacto, las 38 clases en train/valid/test, estratificado (fracción de test por clase entre 14,6 % y 15,8 %), **0 grupos de hoja compartidos entre train y test**.
  - **0 pares casi duplicados entre particiones** hasta umbral 16 bits (de 256). Recién en umbral 20 aparece 1 par y en 24 aparecen 2; a ese nivel ya se juntan hojas parecidas pero distintas, no copias. **No hay fuga de datos; no hay que mover ninguna foto.**
  - 0 pares de ruido de etiqueta (misma foto en dos clases).
  - Desbalance: clase más grande naranja HLB (5.507), más pequeña papa sana (152), razón 36,2x. 54.129 grupos de hoja, solo 176 con más de una foto (confirma la nota del 2026-12-01).
- Problemas: el número "47 imágenes de test con duplicado" que circulaba antes **no se reprodujo**; salía de un umbral distinto y no estaba verificado. Lo correcto, con el código arreglado, es 0.
- Siguiente: EDA para la presentación (ya hay `class_distribution.png` y `samples.png`), luego segmentación E4 y PlantDoc E5. @Juan Pablo: las particiones quedan confirmadas y limpias, puedes entrenar E1 sin esperar.

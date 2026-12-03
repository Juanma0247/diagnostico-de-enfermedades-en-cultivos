# Bitácora de Tomás Rocha Castaño

- GitHub: `Rocha212`
- Rol: **Datos**
- Responsabilidades: descarga, particiones, análisis exploratorio, casi duplicados, segmentación HSV (E4), PlantDoc (E5), dataset de prueba en Hugging Face.
- Tareas detalladas: [GUIA.md](../../GUIA.md).

Cada sesión de trabajo agrega una entrada **arriba** de la lista (la más reciente primero), con el formato de `AGENTS.md`, sección 4.

## Entradas

### 2026-12-02 · Conjunto de prueba publicado en Hugging Face
- Hecho: publiqué la partición de prueba como dataset de Hugging Face para la evaluación en vivo del profesor. Corregí `src/publish_test_set.py`: la versión nueva de `huggingface_hub` (2.5.0) quitó `upload_large_folder`, lo cambié por `upload_folder` (estándar y suficiente para ~125 MB).
- Archivos: `src/publish_test_set.py` (fix), `README.md` (enlace del dataset).
- Resultados:
  - Dataset: **https://huggingface.co/datasets/Rocha21214/plantvillage-test-grupo4**
  - 8.148 imágenes de test organizadas por clase (formato imagefolder) + `classes.json` + `test.csv` + `README`. 8.151 archivos en total, ~125 MB.
  - Login con `hf auth login` (el `huggingface-cli login` de la guía ya no existe en esta versión).
- Problemas: ninguno tras el fix. El script usa carpeta temporal, así que no deja copias en disco.
- Siguiente: pasar el enlace a Juanma (README, ya hecho) y a Lee (para probar el Space con estas imágenes). De mi rol solo quedan las diapositivas de datos.

### 2026-12-02 · PlantDoc E5: descarga y verificación del mapeo
- Hecho: descargué PlantDoc (`python -m src.plantdoc --download`, ~1,9 GB, git clone público) y verifiqué que el diccionario `TO_PLANTVILLAGE` coincide con las carpetas reales del dataset, en train y en test.
- Archivos: ninguno modificado (el mapeo ya estaba correcto); dataset en `data/plantdoc/` (no se sube, va en `.gitignore` bajo `data/`).
- Resultados:
  - **Mapeo correcto:** todas las carpetas que existen están bien mapeadas y todos los destinos existen en `labels/classes.json`. No hubo errores de nombre.
  - **test:** 236 imágenes de campo, cubren **27 de las 38 clases** de PlantVillage.
  - **train:** 2.342 imágenes, cubren 28 clases.
  - Inconsistencia del dataset (no del mapeo): la carpeta `Tomato two spotted spider mites leaf` existe en train pero **no en test**. Por eso test cubre 27 y train 28. `evaluate()` corre sobre test por defecto, así que esa clase de araña roja no se mide a menos que se use `--split train`.
- Problemas / limitación a mencionar en la presentación: varias carpetas "sanas" de PlantDoc (`Apple leaf`, `Tomato leaf`, `grape leaf`...) se mapean a la clase `___healthy`, pero una hoja de campo puede estar enferma y aun así contar como sana. El número de PlantDoc hay que leerlo como "qué tan bien generaliza fuera del fondo de laboratorio", no como una métrica limpia por clase.
- Siguiente: Juan Pablo corre `python -m src.plantdoc --checkpoint <best.pt>` cuando tenga E1 entrenado (E5 depende de su modelo). De mi lado queda publicar el conjunto de prueba en Hugging Face y las diapositivas de datos.

### 2026-12-02 · Segmentación clásica E4: mejora de leaf_mask
- Hecho: corrí la demo de segmentación (`python -m src.segment --demo 12`), detecté dos fallos en `leaf_mask` y los corregí. Agregué un modo `--eval` que mide el IoU contra la segmentación oficial de PlantVillage para tener un número objetivo.
- Archivos: `src/segment.py` (nueva `leaf_mask` + función `evaluate` y flag `--eval`), `reports/eda/segmentation_demo.png`.
- Resultados (muestra estratificada, 2 imágenes por clase, 73 con oficial):
  | Versión | IoU medio vs oficial | Recall de la hoja | IoU < 0,8 |
  | --- | --- | --- | --- |
  | Antes (solo saturación + Otsu) | 0,72 | 0,75 | 45 % |
  | Después (saturación ∪ ExG ∪ tono cálido) | **0,88** | **0,98** | 20 % |
  - El problema del original: Otsu solo sobre la saturación mandaba al fondo las lesiones secas (marrón/amarillo, poca saturación) y las hojas pálidas. Justo las zonas enfermas que hay que conservar.
  - La `leaf_mask` nueva une tres señales antes de la morfología: Otsu sobre saturación, exceso de verde (ExG = 2g−r−b) para hojas verdes, y una máscara de tono cálido para lesiones secas.
  - Efecto secundario menor: a veces entra algo de sombra en el borde. Intercambio aceptable (recall 0,98) frente a perder la lesión.
- Problemas: ninguno que bloquee. La demo usa la versión oficial descargada con `python -m src.download_data --segmented`.
- Siguiente: **ojo, aclaración importante** → el experimento E4 que entrena Juan Pablo usa la segmentación **oficial** de PlantVillage (`--segmented`), ya descargada. Nuestra segmentación HSV es valor agregado para la presentación (técnicas clásicas de PDI) y para esta comparación; no alimenta el entrenamiento salvo que el grupo decida lo contrario. Sigue PlantDoc (E5).

### 2026-12-02 · EDA para la presentación
- Hecho: regeneré el análisis exploratorio con `python -m src.eda` sobre las particiones ya confirmadas, revisé las dos figuras y saqué las conclusiones para el punto 3 de la presentación (descripción de los datos).
- Archivos: `reports/eda/class_distribution.png` (desbalance por partición), `reports/eda/samples.png` (una foto por clase), `reports/eda/class_counts.csv`, `reports/eda/summary.json`.
- Resultados / conclusiones (números verificados):
  1. **Tamaño y estructura:** 54.305 imágenes, 38 clases, 14 cultivos. 12 clases son hojas sanas y 26 son enfermedades; las sanas son el 27,8 % de las fotos. Todas las imágenes son 256x256.
  2. **Desbalance fuerte:** la clase más grande (naranja HLB, 5.507) es 36,2x la más pequeña (papa sana, 152). Solo las 3 clases más grandes (naranja HLB, tomate TYLCV, soya sana) ya son el 29 % del dataset. Por eso la métrica principal es **F1-macro** (pesa igual cada clase) y se prueban pérdidas para minoritarias (Focal, CE ponderada, E3).
  3. **Dominan unos pocos cultivos:** tomate solo tiene 18.160 fotos (un tercio del total, 10 de las 38 clases); frambuesa apenas 371. El modelo verá mucho más tomate que frambuesa.
  4. **Sesgo de fondo (limitación clave):** en `samples.png` casi todas las hojas están sobre el mismo fondo gris de laboratorio, recortadas igual. El modelo puede aprender el fondo en vez de la hoja. Esto motiva E4 (segmentar la hoja) y E5 (evaluar en PlantDoc, fotos de campo con fondo real).
  5. **Particiones sanas:** la figura de distribución muestra que train/valid/test mantienen la proporción 70/15/15 en cada clase (estratificación correcta).
- Problemas: ninguno. La figura de muestras pesa ~5 MB; está bien para el repo (muy por debajo del límite de 50 MB de AGENTS.md).
- Siguiente: segmentación clásica E4 (`python -m src.segment --demo 10`) y luego PlantDoc E5. Las conclusiones 1-4 van a las diapositivas de datos.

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

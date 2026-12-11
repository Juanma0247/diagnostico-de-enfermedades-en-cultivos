# Bitácora de Juan Manuel Díaz Gómez

- GitHub: `Juanma0247`
- Rol: **Móvil y documentación**
- Responsabilidades: app Android, README, estructura del repositorio, informe LaTeX, integración de la presentación, proyección del producto.
- Tareas detalladas: [GUIA.md](../../GUIA.md).

Cada sesión de trabajo agrega una entrada **arriba** de la lista (la más reciente primero), con el formato de `AGENTS.md`, sección 4.

## Entradas

### 2026-12-11 · Curvas de E1 más grandes en la diapositiva 9
- Hecho: la figura de curvas de E1 ocupa todo el ancho de la diapositiva 9 (antes el 84 %) y `plot_curves` la dibuja en 10 × 3,5 pulgadas en lugar de 12 × 4,5, así que ejes, números y leyendas se ven más grandes al proyectarla. Se volvió a ejecutar el notebook 00, que es el que genera `reports/metrics/e1_mnv3_ce/curves.png`.
- Archivos: `src/plots.py`, `reports/metrics/e1_mnv3_ce/curves.png`, `notebooks/00_presentacion.ipynb`, `docs/presentacion/presentacion.tex` y `.pdf`, `docs/ESTADO.md`.
- Resultados: diapositiva 9 revisada como imagen; la figura y el pie caben en el marco.
- Problemas: ninguno.
- Siguiente: sustentación.

### 2026-12-11 · Iconos sutiles en la diapositiva 2
- Hecho: cada párrafo de la diapositiva 2 lleva a la izquierda un icono de la app en una sola tinta azul clara (hoja enferma, papa y sombrero de técnico), y la pregunta de trabajo un celular a la derecha. Cada icono está centrado en la altura de su párrafo y lo corta el borde de la diapositiva, así que se ve el 70 %. Los dibujos salen de los trazados de `android/tools/gen_icons.py` (`disease`, `crop_potato`, `hat`, `phone`) con TikZ (comandos `\edgeicon` e `\iconmark`). La columna de la pregunta se angostó un poco para dejar sitio al celular.
- Archivos: `docs/presentacion/presentacion.tex` y `.pdf`, `docs/ESTADO.md`.
- Resultados: diapositiva 2 revisada como imagen; ya no tiene avisos de desbordamiento.
- Problemas: ninguno.
- Siguiente: sustentación.

### 2026-12-11 · Diapositivas sin palabras cortadas
- Hecho: se desactivó la división de palabras en toda la presentación (`\hyphenpenalty` y `\exhyphenpenalty` en 10000), también en los guiones propios de palabras como "F1-macro". Se corregían "Lado cor-to" (diapositiva 3), "lado cor-to" (diapositiva 6) y la dirección del repositorio bajo el QR de la diapositiva 16, que ahora dice "Repositorio en GitHub" como en la diapositiva final. En la 16, el bloque de comandos pasa a letra más pequeña para que no toque el QR.
- Archivos: `docs/presentacion/presentacion.tex` y `.pdf`, `docs/ESTADO.md`.
- Resultados: el texto extraído del PDF no tiene ninguna línea terminada en guion; todas las diapositivas se revisaron como imagen. Los avisos de desbordamiento son los mismos de antes o menores.
- Problemas: ninguno.
- Siguiente: sustentación.

### 2026-12-11 · Portada nueva con el logo de la UNAL y el icono de la app
- Hecho: la portada de las diapositivas pasa a un diseño propio: logo de la UNAL arriba a la izquierda, icono de la app junto al título y subtítulo, línea azul, integrantes y una línea con el curso, el profesor y "Sede Manizales". Se quitaron la fecha y "Universidad Nacional de Colombia, sede Manizales", porque el logo ya lo dice. El icono se dibuja en TikZ a partir del vector de `android/app/src/main/res/drawable/ic_launcher.xml`, con sus colores y recortado como en el celular. Además, se corrigió `juanma.py` en juanma.cc para que registre su fuente con ruta absoluta (commit `788ec10` del repositorio del sitio, ya desplegado).
- Archivos: `docs/presentacion/presentacion.tex` y `.pdf`, `docs/presentacion/logos/unal.pdf` (logo oficial, recortado al incluirlo), `docs/ESTADO.md`.
- Resultados: portada revisada como imagen; cabe en el marco.
- Problemas: ninguno. La copia de `f.otf` en la celda de preparación del notebook 00 ya no hace falta con el `juanma.py` corregido, pero no estorba y se deja.
- Siguiente: sustentación.

### 2026-12-11 · Diapositivas sin etiquetas de obligatorio ni pie de página
- Hecho: se quitaron de las diapositivas las etiquetas "[Obligatorio N]" (comando `\obl`) y el pie de página "Grupo 4 · Diagnóstico de enfermedades en hojas"; queda el número de página. En `GUION.md` se dice en qué diapositivas está cada punto obligatorio (2, 3, 4, 7, 9, 10, 12 y 16) y que el minuto de inicio de cada bloque ya no aparece en las diapositivas.
- Archivos: `docs/presentacion/presentacion.tex` y `.pdf`, `docs/presentacion/GUION.md`, `docs/ESTADO.md`.
- Resultados: PDF recompilado; las diapositivas 2, 3, 4, 7, 9, 10, 12 y 16 se revisaron como imagen. Hay un aviso de desbordamiento menos que antes.
- Problemas: ninguno. El notebook 00 no cambia: no tenía esas etiquetas.
- Siguiente: sustentación.

### 2026-12-11 · Paleta azul en figuras y diapositivas, clases en español
- Hecho: el notebook 00 empieza con `exec(__import__('requests').get('https://juanma.cc/juanma.py').text)`, que fija la fuente serif y la paleta de azules de matplotlib. Las figuras que usa la presentación ahora las dibuja el propio notebook con `src/plots.py` (que toma colores y colormap del estilo activo) y se guardan en `reports/` con su nombre de siempre: distribución de clases, muestras, curvas de E1, comparación E1-E3 y matrices de confusión (prueba normal y sin fondo). Los nombres de las clases salen en español desde `labels/classes.json` en figuras y tablas del notebook. Las dos figuras de Lee de E6-Q03 se redibujaron con sus mismos datos en `reports/benchmark/eficiencia_E6-Q03.png` y `optimizacion_int8_E6-Q03.png` (los originales de Lee no se tocaron); en la de calibración el eje de los porcentajes ya no empieza en 0, para que se vea la diferencia entre Q02 y Q03. La matriz de confusión deja en blanco las celdas vacías y usa una escala de potencia para que los errores se vean. En las diapositivas, el verde del tema pasa a los azules `3366CC` y `1A3A6B`, se quitaron los tiempos de las etiquetas de expositor (quedan los nombres) y "Juan Pablo" pasa a "Juanpa" en esas etiquetas. Verde en el notebook (barras de F1, aciertos, botón) pasa a azul; el rojo se deja solo para los errores de la demostración.
- Archivos: `src/plots.py`, `src/eda.py`, `notebooks/00_presentacion.ipynb`, `reports/eda/{class_distribution,samples}.png`, `reports/metrics/e1_mnv3_ce/{curves,test_confusion}.png`, `reports/metrics/e1_mnv3_ce/segmented/test_confusion.png`, `reports/comparacion_E1_E3/curvas_comparativas_E1_E3.png`, `reports/benchmark/{eficiencia,optimizacion_int8}_E6-Q03.png`, `docs/presentacion/presentacion.tex` y `.pdf`, `README.md`, `docs/DECISIONES.md`, `docs/ESTADO.md`.
- Resultados: notebook 00 reejecutado completo con `nbclient` sin errores. Presentación recompilada: los avisos de desbordamiento son los mismos de la versión anterior; portada, diapositivas 3, 4 y 9 y anexos A a F revisados como imagen.
- Problemas: `juanma.py` registra la fuente con la ruta relativa `f.otf`, y la celda de preparación cambia de carpeta al repositorio (también en Colab), con lo que matplotlib volvía a la fuente por defecto. La celda de preparación copia `f.otf` a la carpeta del repositorio (está en `.gitignore`). El `.venv` necesitó `seaborn`, que `juanma.py` importa.
- Siguiente: sustentación. El informe no tiene figuras, así que no cambia. Notebook 02 aún dibuja `curvas_comparativas_E1_E3.png` con su propio código si alguien lo vuelve a ejecutar.

### 2026-12-11 · Moto e13 con 303 ms exactos
- Hecho: la latencia del Moto e13 dejaba de ser aproximada ("unos 300", "∼300") y pasa a ser 303 ms, el valor que muestra la captura de la app. Se quitó la nota de "media según el grupo" del CSV, porque solo hay una foto medida.
- Archivos: `reports/dispositivos/latencias.csv`, `reports/dispositivos/README.md`, `docs/EXPERIMENTOS.md`, `docs/presentacion/presentacion.tex` y `.pdf`, `docs/presentacion/GUION.md`, `docs/informe/proyecto.tex` y `.pdf`, `notebooks/00_presentacion.ipynb`, `README.md`, `docs/ESTADO.md`.
- Resultados: diapositivas 15 (tabla de la app) y 17 (conclusiones) revisadas como imagen; caben en el marco. Notebook 00 reejecutado.
- Problemas: ninguno.
- Siguiente: sustentación.

### 2026-12-10 · Prueba en un Redmi 10 y sin etiquetas de gama
- Hecho: se agregó el Xiaomi Redmi 10 (4 GB de RAM) a las pruebas en celulares. Se quitaron las etiquetas de gama (alta, media, baja) de los celulares: columna `gama` del CSV y de la tabla del notebook 00, tabla de `reports/dispositivos/README.md`, `EXPERIMENTOS.md`, diapositivas, guion, informe, README y ESTADO. Las frases sobre el público objetivo ("celulares de gama media" en GUIA, ROADMAP y la propuesta) y las entradas viejas de esta bitácora se dejaron, porque no etiquetan un celular probado.
- Archivos: `reports/dispositivos/xiaomi-redmi-10-4gb/` (2 capturas), `reports/dispositivos/latencias.csv`, `reports/dispositivos/README.md`, `docs/EXPERIMENTOS.md`, `docs/presentacion/presentacion.tex` y `.pdf`, `docs/presentacion/GUION.md`, `docs/informe/proyecto.tex` y `.pdf`, `notebooks/00_presentacion.ipynb`, `README.md`, `docs/ESTADO.md`.
- Resultados: Redmi 10: 136 ms por foto (una foto); hoja de manzano con podredumbre negra, 93 % de confianza. Diapositiva de la app con cuatro celulares y anexo G con cuatro capturas (revisadas como imagen, caben en el marco).
- Problemas: falta confirmar el procesador y la versión de Android del Redmi 10 (y del Redmi 12). Las capturas llegaron por WhatsApp. Para que la diapositiva de la app no se saliera del marco se acortaron las dos viñetas.
- Siguiente: ensayo de la sustentación; confirmar los procesadores de los Redmi.

### 2026-12-08 · Capturas de la app por celular y prueba en un Redmi 12
- Hecho: carpeta nueva `reports/dispositivos/`, con una subcarpeta por celular y un README que explica cómo agregar pruebas nuevas (nombres de carpeta y de archivo, tablas de celulares y de pruebas). Se guardaron las capturas del Xiaomi Redmi 12 (4 GB, llegaron por WhatsApp) y del Motorola Moto e13 (2 GB), y una copia de las del S23 Ultra. El Redmi 12 se anotó en `EXPERIMENTOS.md`, en la diapositiva de la app, el guion, el informe, el notebook 00 y el README.
- Archivos: `reports/dispositivos/`, `docs/EXPERIMENTOS.md`, `docs/presentacion/presentacion.tex`, `presentacion.pdf`, `GUION.md`, `docs/informe/proyecto.tex`, `proyecto.pdf`, `notebooks/00_presentacion.ipynb`, `README.md`, `docs/ESTADO.md`.
- Resultados: Redmi 12: 101 ms por foto; una hoja de manzano en el árbol, con fondo real, salió como sarna del manzano con solo 14 % de confianza (la app avisa confianza baja). Moto e13: 303 ms; una hoja de maíz salió como tizón foliar del norte con 80 %. S23 Ultra: 2 ms; mancha bacteriana del tomate con 85 %.
- Problemas: falta confirmar el procesador y la versión de Android del Redmi 12 y la versión de Android del Moto e13.
- Siguiente: guardar en `reports/dispositivos/` las pruebas de otros celulares a medida que lleguen.
- Corrección de la misma sesión: la prueba en celulares mide **solo velocidad**, porque el modelo es el mismo en todos; la exactitud se mide en E1, E4 y E5. `reports/dispositivos/` se reorganizó alrededor de la latencia, con `latencias.csv` como fuente única. Se agregó el anexo G (captura del resultado de cada celular con su latencia) y una sección "Velocidad en cada celular" en la sección 11 del notebook 00, que lee el CSV. La regla 6 de `AGENTS.md`, sección 4, ahora pide revisar en cada actualización del repositorio si el cambio va a las diapositivas y al notebook 00, y decidir dónde (diapositiva principal, anexo o sección del notebook).

### 2026-12-08 · E4 y E5 en la presentación, el Colab y el informe
- Hecho: los resultados de E4 y E5 pasaron a todo lo que ve el profesor. Diapositiva 11 nueva, "Fuera del laboratorio", que presenta Juan Pablo; conclusiones actualizadas y anexo F con la matriz de confusión sin fondo. Cronograma del guion ajustado a 20:00. Notebook 00 con E4 y E5 en la sección 7 y en la tabla de la sección 12, reejecutado completo. Informe con un párrafo y dos filas nuevas. README con la tabla "Fuera del laboratorio". Regla nueva en `AGENTS.md` (sección 4, punto 6) para que todo cambio relevante llegue al Colab de presentación y a las diapositivas.
- Archivos: `docs/presentacion/presentacion.tex`, `presentacion.pdf`, `GUION.md`, `notebooks/00_presentacion.ipynb`, `docs/informe/proyecto.tex`, `proyecto.pdf`, `README.md`, `AGENTS.md`, `docs/DECISIONES.md`, `docs/ESTADO.md`.
- Resultados: presentación de 18 diapositivas y 6 anexos. Demostración de 4:30 a 4:00, conclusiones de 1:00 a 0:45 y cierre de 0:45 a 0:30, para darle 1:00 a la diapositiva 11. El notebook 00 se ejecuta sin errores.
- Problemas: `jupyter execute --inplace` en Windows guardó el notebook con los acentos dañados (lo lee con la codificación del sistema). Se restauró y se ejecutó con `nbclient` en UTF-8; la advertencia quedó en `AGENTS.md`.
- Siguiente: Juan Pablo revisa y ensaya la diapositiva 11; en el ensayo del 10 de diciembre comprobar que la demostración cabe en 4:00.

### 2026-12-08 · E4 y E5 con el modelo E1
- Hecho: E4 en su versión sin reentrenar (E1 evaluado en las 8.148 fotos de prueba con el fondo eliminado) y E5 (E1 en las 236 fotos de campo de PlantDoc). Se agregó `--segmented` a `src.evaluate`, los reportes de checkpoints de `models/release/` ya no caen en `reports/metrics/release/` (`experiment_name` en `src/utils.py`) y se corrigió la resolución de rutas segmentadas (`to_segmented` en `src/data.py`).
- Archivos: `src/data.py`, `src/evaluate.py`, `src/plantdoc.py`, `src/utils.py`, `reports/metrics/e1_mnv3_ce/segmented/`, `reports/metrics/e1_mnv3_ce/plantdoc_metrics.json`, `docs/EXPERIMENTOS.md`, `docs/ESTADO.md`, `README.md`.
- Resultados: E4: F1-macro 0,9963 → 0,7925, exactitud 0,7959, top-3 0,9525; la clase que más cae es Tomato Bacterial_spot (F1 0,05) y Tomato Late_blight absorbe muchos errores. E5: exactitud 0,3475, F1-macro 0,2306, top-3 0,5636 (0,3771 de exactitud restringiendo a las 27 clases compartidas).
- Problemas: `segmented_path` fallaba en 1.196 imágenes (toda Corn Common_rust tiene prefijo UUID en `raw/segmented`, y 4 de entrenamiento no tienen versión segmentada); el entrenamiento E4 de Juan Pablo con `--segmented` también se habría caído. PlantDoc tiene 5 archivos de prueba con `?` en el nombre que no se pueden crear en Windows; se extrajeron con `_`.
- Siguiente: llevar E4 y E5 a las diapositivas (límites del modelo; Juan Pablo, puntos 4 a 6). Reentrenar E4 con `--segmented` es opcional.

### 2026-12-08 · Diapositivas de la sustentación y app en gama baja
- Hecho: diapositivas en LaTeX Beamer (tema Metropolis, 16:9): 17 diapositivas con los 8 puntos obligatorios marcados, más 5 anexos para preguntas. Las figuras se leen de `reports/` y hay QR al repositorio, a Colab y al APK. Guion reescrito con el cronograma de 20 minutos, la idea clave de cada diapositiva y el protocolo de la demostración. Registro de la prueba del grupo en un Moto e13 y con fotos de hojas descargadas de internet. Ejecución completa del notebook 00 cronometrada.
- Archivos: `docs/presentacion/presentacion.tex`, `presentacion.pdf`, `GUION.md`, `reports/eda/segmentation_demo_3rows.png` (recorte de la figura de Tomás), `docs/EXPERIMENTOS.md`, `docs/informe/proyecto.tex`, `proyecto.pdf`, `README.md`, `docs/ESTADO.md`, `docs/DECISIONES.md`, `notebooks/00_presentacion.ipynb` (texto de la sección de la app), `.gitignore`.
- Resultados: el notebook 00 se ejecuta completo en 111 s en local, sin entrenar (usa `models/release/`); en Colab se esperan 3 a 4 minutos más por el clon y la instalación de ExecuTorch. Moto e13 (2 GB de RAM): unos 300 ms por foto con E1 INT8. Las fotos de internet de las 38 clases se clasificaron bien (prueba cualitativa, sin conteo).
- Problemas: la tabla del benchmark en el informe se salía del margen por la nota al pie; la nota pasó debajo de la tabla. Queda un desborde menor y anterior en la sección de la app.
- Siguiente: probar la sección 13 en Colab real; ensayo cronometrado el 10 de diciembre; cada integrante revisa sus diapositivas.

### 2026-12-08 · App 0.2.0-beta probada en el S23 Ultra
- Hecho: instalación de la 0.2.0-beta encima de la 0.1.0 por adb inalámbrico (la firma coincide, no hubo que desinstalar). Diagnósticos con imágenes del álbum `Pictures/PruebasCultivos` elegidas desde la galería de la app. Capturas de diagnóstico nuevas en `reports/figures/` y en la página de juanma.cc (composición `diagnostico-cultivos-resultado.png`, subida a Cloudinary). Latencia anotada en `EXPERIMENTOS.md`, README, ESTADO, informe y notebook 00.
- Archivos: `reports/figures/app_diagnostico.png`, `app_diagnostico_2.png`, `notebooks/00_presentacion.ipynb`, `docs/EXPERIMENTOS.md`, `docs/informe/proyecto.tex`, `proyecto.pdf`, `README.md`, `docs/ESTADO.md`.
- Resultados: el modelo carga sin errores y la caché se renovó (la app instalada antes tenía el `.pte` FP32 de 17 MB). Latencia de `module.forward` en el S23 Ultra (Snapdragon 8 Gen 2): 19 ms la primera foto y 2 a 7 ms las siguientes (3,6 ms de media en 7 fotos), frente a 99 ms de la línea base FP32. Confianzas de 81 a 92 % en 7 de 8 fotos; una salió con 39 % (la app muestra el aviso de confianza baja).
- Problemas: el PC y el celular estaban en redes distintas (192.168.1.x y 192.168.0.x) hasta que se pasaron a la misma. La conexión adb se cortó una vez a mitad de la instalación; se resolvió copiando el APK al teléfono y usando `pm install`. El selector de fotos se abrió en la vista general y la automatización alcanzó a clasificar dos fotos personales (solo en el teléfono, nada se guardó ni salió); se corrigió para no tocar imágenes fuera del álbum de prueba y esos resultados se descartaron. El selector solo muestra fechas, así que no se comprobó la clase real de cada foto en el teléfono (la exactitud ya está medida en las 8.148 imágenes de prueba). La pantalla de ajustes no se capturó porque el teléfono se bloqueó.
- Siguiente: probar la demostración en Colab real; fotos de hojas reales de campo; un segundo celular de gama media; diapositivas.

### 2026-12-08 · Release 0.2.0-beta, demostración en Colab y MobileNetV2 en prueba
- Hecho: Release `v0.2.0-beta` publicado en GitHub con `diagnostico-cultivos.apk` (E1 INT8 Q03). Página de juanma.cc con la versión 0.2.0-beta, 31 MB, números de E1 y gráfica de benchmark regenerada (subida a Cloudinary). Se descarta el Space de Hugging Face (HTTP 402): la demostración del modelo pasa a la sección 13 del notebook 00 en Colab, con botones para imagen de prueba al azar, por número, lote de 10 o foto propia, clasificadas con `android.pte` y un marcador de aciertos. Documentación (README, AGENTS, GUIA, GUION, ESTADO, DECISIONES, notebook 03) ajustada a ese cambio. Checkpoint de `e2_mnv2_ce` copiado del Drive de Juan Pablo y evaluado en prueba.
- Archivos: `notebooks/00_presentacion.ipynb`, `notebooks/03_exportacion_space.ipynb`, `reports/metrics/e2_mnv2_ce/`, `reports/comparacion_E1_E3/tabla_comparacion_E1_E3.csv`, `docs/informe/proyecto.tex`, `proyecto.pdf`, `README.md`, `AGENTS.md`, `GUIA.md`, `docs/presentacion/GUION.md`, `docs/ESTADO.md`, `docs/EXPERIMENTOS.md`, `docs/DECISIONES.md`.
- Resultados: MobileNetV2 en prueba: F1-macro 0,9941, exactitud 0,9962, top-3 1,000 (E1 sigue siendo el mejor, 0,9963). Demostración probada en local simulando Colab (sin PlantVillage): 12 de 12 aciertos, 13 a 20 ms por imagen con ExecuTorch INT8. El enlace `releases/latest/download/diagnostico-cultivos.apk` entrega el APK nuevo (30,7 MB).
- Problemas: el celular no aparece por mDNS ni hay IP guardada; la prueba física sigue pendiente. La demostración no se ha corrido todavía dentro de Colab real.
- Siguiente: abrir el notebook 00 en Colab y probar la sección 13; instalar la app en el S23 Ultra con la IP y el puerto de la depuración inalámbrica, medir la latencia; diapositivas.

### 2026-12-08 · App con el modelo E1 y repositorio al día con E1-E3
- Hecho: revisión de todo lo que subieron Juan Pablo (E1, E2, E3) y Lee (exportación E1, INT8 Q03, benchmark, validaciones W66 y W67). App 0.2.0-beta: compila con el `android.pte` de Lee (E1 INT8 Q03), la caché del modelo se renueva en cada instalación (antes solo si cambiaba el tamaño) y las fotos grandes se reducen en dos pasos para imitar el antialias de PIL. Notebook de entrenamiento de Juan Pablo ejecutable desde el repo: `run_fast.py` pasó de escribirse en `/content` a `src/run_fast.py` (`python -m src.run_fast src.train ...`). Botón "Abrir en Colab" en los cuatro notebooks. Notebook 03 con la exportación Q03 de Lee (antes usaba la calibración de 256 al azar) y sin sobrescribir `models/release/`. Tabla `reports/comparacion_E1_E3/` corregida: la columna de F1 de validación salía en 0 (buscaba otra clave) y MobileNetV2 aparecía con 0 en prueba aunque no se evaluó. E1-E3 registrados en `EXPERIMENTOS.md`. Notebook 00 con E1, sección nueva de comparación E1-E3 y figura de calibración Q02/Q03, ejecutado. Informe LaTeX con resultados E1-E3 y Tabla 4 de E1, PDF recompilado. README, GUIA, ESTADO y DECISIONES al día.
- Archivos: `android/app/build.gradle.kts`, `android/app/src/main/java/co/edu/unal/cultivos/LeafClassifier.kt`, `MainActivity.kt`, `src/run_fast.py`, `notebooks/00_presentacion.ipynb`, `01_datos_eda.ipynb`, `02_entrenamiento.ipynb`, `03_exportacion_space.ipynb`, `reports/comparacion_E1_E3/tabla_comparacion_E1_E3.csv`, `docs/informe/proyecto.tex`, `proyecto.pdf`, `README.md`, `GUIA.md`, `docs/ESTADO.md`, `docs/EXPERIMENTOS.md`, `docs/DECISIONES.md`.
- Resultados: APK de release de 31 MB (antes 41 MB); el `model.pte` dentro del APK tiene el mismo SHA-256 que el `android.pte` de Lee (`03af31a1…`). Simulación de preprocesamiento (380 imágenes de prueba ampliadas a 1024 px con ruido): paso único 99,47 % de coincidencia con PIL, dos pasos 100 %. El exportador Q03 de Lee corrido desde el repo reproduce el FP32 byte a byte; el INT8 sale con bytes distintos (versión de torch 2.15 frente a 2.14), lo esperable. Notebook 00 sin errores; PyTorch y `.pte` difieren 7,75e-7.
- Problemas: el celular no estaba disponible por adb inalámbrico, así que la 0.2.0-beta no se probó en el teléfono ni se midió la latencia. La carpeta de Drive de Juan Pablo aparece vacía desde la cuenta de Juanma (solo las subcarpetas), por eso `e2_mnv2_ce` no se pudo evaluar en prueba. Mis pruebas locales del notebook 00 y 03 (ruta absoluta a `Downloads`) quedaron en `git stash`, sin subir.
- Siguiente: instalar la 0.2.0-beta en el S23 Ultra (`android/deploy.ps1`), probar hojas reales y anotar la latencia; actualizar versión y tamaño en la página de juanma.cc; diapositivas. Juan Pablo: evaluar `e2_mnv2_ce` en prueba. Lee: Space en línea.

### 2026-12-04 · Notebook de presentación autónomo (Colab)
- Hecho: `notebooks/00_presentacion.ipynb` corre con "Run All" aunque se descargue solo. La primera celda busca el repositorio y, si no está (Colab), lo clona desde GitHub e instala lo que falte (incluido `executorch==1.5.1`). Botón "Abrir en Colab". Sin PlantVillage, los ejemplos usan 8 imágenes de prueba incluidas en `notebooks/assets/examples/` (las de `space/examples/` no están en git). La comparación PyTorch vs `.pte` corre en un proceso aparte para que un runtime incompatible no tumbe el kernel; si falla, el notebook lo dice y sigue.
- Archivos: `notebooks/00_presentacion.ipynb`, `notebooks/assets/examples/`.
- Resultados: probado copiando solo el notebook a una carpeta vacía: clonó el repo y terminó sin errores (diferencia PyTorch vs `.pte` de 2,15e-6).
- Problemas: no se probó dentro de Colab mismo; ahí la instalación de ExecuTorch depende de la versión de torch que traiga Colab, por eso quedó protegida.
- Siguiente: abrirlo en Colab con el botón para confirmar.

### 2026-12-04 · APK publicado y página de descarga en juanma.cc
- Hecho: APK de release (minificado) probado en el S23 Ultra con un análisis completo (tomate sano, 71 %) y publicado como Release `v0.1.0-beta` en GitHub con el nombre fijo `diagnostico-cultivos.apk`, para que el enlace `releases/latest/download/diagnostico-cultivos.apk` siempre baje la última versión. Página del proyecto en juanma.cc (`/projects/built/diagnostico-cultivos`) con resumen del repositorio, capturas, benchmark y sección de instalación con QR. Capturas del diagnóstico en la app; las de inicio y ajustes del día anterior habían salido negras (teléfono bloqueado) y se repitieron. Notebook 00 vuelto a ejecutar con las 4 pantallas.
- Archivos: `reports/figures/app_*.png`, `notebooks/00_presentacion.ipynb`, `README.md`, `GUIA.md`, `docs/ESTADO.md`.
- Resultados: APK de 41 MB (3 ABI). En la captura, una hoja con Septoria se diagnosticó en 99 ms con 40 % de confianza (la línea base es poco segura y la app lo advierte).
- Problemas: ninguno.
- Siguiente: con E1, nuevo Release con el mismo nombre de archivo y actualizar versión y tamaño en `built.ts` del sitio.

### 2026-12-03 · Notebook de presentación de todo el proyecto
- Hecho: `notebooks/00_presentacion.ipynb`, ejecutado y con salidas guardadas, que recorre las 12 etapas: problema, dataset y particiones (sin fuga, 0 casi duplicados), preprocesamiento y aumento con ejemplo visual, arquitectura (dónde se define en `src/models.py`, código de `build_model`, cabeza, parámetros por fase y comparación con MobileNetV2 y ResNet-18), pérdidas y métricas, entrenamiento en dos fases con curvas, rendimiento en prueba (F1 por clase, matriz de confusión, confusiones), elección de tecnologías, exportación ExecuTorch con comprobación en vivo PyTorch vs `.pte`, benchmark con gráficas, Space y app (capturas) y reproducibilidad. Solo llama a `src/` y lee `reports/`; cambiar `EXPERIMENT` lo actualiza con E1.
- Archivos: `notebooks/00_presentacion.ipynb`, `reports/figures/app_inicio.png`, `reports/figures/app_ajustes.png`, `README.md`, `AGENTS.md`, `docs/ESTADO.md`.
- Resultados: se ejecuta en CPU en menos de 1 minuto; 2,9 MB con las figuras comprimidas. Comprobación en vivo: diferencia máxima PyTorch vs `.pte` de 7,8e-7.
- Problemas: para ejecutarlo en local hacen falta `nbclient` e `ipykernel` en el entorno (instalados en `.venv`).
- Siguiente: volver a ejecutarlo con `EXPERIMENT = "e1_mnv3_ce"` cuando Juan Pablo y Lee suban E1 y su benchmark.

### 2026-12-03 · Guía al día con el trabajo de datos
- Hecho: revisión de lo que subió Tomás (particiones, dedup corregido, EDA, segmentación, PlantDoc y test en Hugging Face). Guía actualizada: tarea de publicar el test marcada y `huggingface-cli login` cambiado por `hf auth login`, también en el docstring de `space/deploy.py`.
- Archivos: `GUIA.md`, `space/deploy.py`.
- Resultados: README y ESTADO ya tenían el enlace del dataset.
- Problemas: ninguno.
- Siguiente: Lee crea el Space en CPU gratuita y lo prueba con el dataset de Tomás.

### 2026-12-03 · Interfaz con estilo agronómico e íconos propios
- Hecho: rediseño de la app con paleta de campo (follaje, hoja, brote, tierra, trigo, crema y óxido para enfermedad). Banner con el logo de la app cuya franja de tierra se extiende a lo ancho, con surcos y brotes. Set de 37 íconos propios con un mismo estilo (relleno plano y contorno verde redondeado), generados por `android/tools/gen_icons.py`: 14 cultivos, acciones, consejos, estados y ajustes. Tarjeta de resultado con medidor de confianza animado, distintivo sana o enfermedad, agente causal, recomendación y barras de otras posibilidades. Pantalla nueva "Ajustes e información" (engranaje del banner) con interruptores guardados en el teléfono (consejos, otras posibilidades, tiempo de análisis) e información de la app. 76 imágenes de prueba (2 por clase de la partición de prueba) copiadas al celular en `Pictures/PruebasCultivos`.
- Archivos: `android/app/src/main/java/co/edu/unal/cultivos/MainActivity.kt`, `Prefs.kt`, `android/app/src/main/res/drawable/ic_*.xml`, `android/tools/gen_icons.py`, `android/deploy.ps1`, `themes.xml`.
- Resultados: probada en el S23 Ultra; una hoja de fresa de prueba dio "Quemadura de la hoja" con 97 %.
- Problemas: ninguno.
- Siguiente: probar con fotos reales de campo.

### 2026-12-03 · App instalada en el celular por adb inalámbrico
- Hecho: vinculación del Samsung S23 Ultra (Android 17) por depuración inalámbrica; instalación y arranque de la app beta con la línea base FP32. Script `android/deploy.ps1` para compilar, instalar y abrir la app en un paso (busca el teléfono por mDNS; acepta `-Target IP:puerto` y `-Pair IP:puerto -Code 123456`).
- Archivos: `android/deploy.ps1`, `.gitignore`, `GUIA.md`, `docs/ESTADO.md`.
- Resultados: la app abre sin cierres en el teléfono.
- Problemas: el puerto de la depuración inalámbrica cambia; si `adb connect` falla, hay que volver a vincular con el código del teléfono.
- Siguiente: probar diagnósticos con fotos reales de hojas y medir la latencia en el teléfono.

### 2026-12-01 · Estructura inicial del repositorio
- Hecho: estructura completa del repositorio con Claude Code: código de datos, entrenamiento, evaluación, exportación y benchmark en `src/`; notebooks de Colab por rol; Space de Gradio; app Android (Kotlin + Compose + executorch-android 1.5.1); documentación (README, GUIA, AGENTS, ROADMAP, estado, decisiones, bitácoras, guion de la presentación) e informe LaTeX con la propuesta.
- Archivos: todo el repositorio.
- Resultados: particiones generadas, línea base entrenada en CPU y exportada a `.pte` (ver `docs/EXPERIMENTOS.md`); la app compila con `./gradlew assembleDebug`. Línea base: F1-macro 0,914 en prueba; ExecuTorch FP32 2,7x más rápido que PyTorch, INT8 pierde 6 puntos de F1 (128 imágenes de calibración). `android.pte` = FP32. Space probado en local con 24 ejemplos. No se probó en un celular (ninguno conectado).
- Problemas: la descarga de PlantVillage por git sparse tarda (unos 1,3 GB); en Colab conviene descargar en `/content` y no en Drive.
- Siguiente: probar la app en un celular con la línea base; esperar el modelo E1 de Juan Pablo.

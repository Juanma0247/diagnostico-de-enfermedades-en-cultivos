# Guion de la presentación

Sustentación: viernes 11 de diciembre de 2026. Tiempo máximo: **20 minutos**, incluida la prueba del profesor. Los 8 puntos que el profesor pide de forma explícita están en las diapositivas 2, 3, 4, 7, 9, 10, 12 y 16 (en ese orden), sin etiqueta en la diapositiva.

## Diapositivas

- PDF para proyectar: [presentacion.pdf](presentacion.pdf) (18 diapositivas y 7 anexos para preguntas).
- Fuente: [presentacion.tex](presentacion.tex), en LaTeX Beamer (tema Metropolis, 16:9).
- Compilar desde esta carpeta: `pdflatex presentacion.tex` dos veces.
- Todas las figuras se leen directamente de `reports/`. Si cambia una figura o un número, se recompila y la presentación queda al día.

**Por qué Beamer y no PowerPoint o Google Slides:**
- El informe ya está en LaTeX, así que tipografía y números quedan iguales en los dos documentos.
- La fuente vive en el repositorio, con historial, igual que el resto del proyecto.
- El PDF se ve igual en cualquier computador o proyector, sin depender de fuentes instaladas ni de internet.
- Los QR (repositorio, Colab y APK) se generan desde los enlaces reales.

Cada diapositiva lleva arriba a la derecha el nombre de quien la presenta. El minuto en que empieza cada bloque está solo en el cronograma de abajo, no en las diapositivas.

## Cronograma (20:00)

| Inicio | Duración | # | Diapositiva | Quién | Idea que debe quedar |
| --- | --- | --- | --- | --- | --- |
| 0:00 | 0:20 | 1 | Portada | Juanma | Grupo, título y que el modelo corre dentro del celular |
| 0:20 | 1:00 | 2 | Problema [Oblig. 1] | Juanma | Pérdidas del 17 al 30 %, 100.000 familias paperas, sin agrónomo ni internet; la pregunta de trabajo |
| 1:20 | 1:10 | 3 | Qué construimos [Oblig. 2] | Juanma | El flujo completo en una línea; clasificación porque es el uso real y corre en el celular; la segmentación es preprocesamiento |
| 2:30 | 1:00 | 4 | Base de datos [Oblig. 3] | Tomás | 54.305 imágenes, 38 clases, desbalance 36×, de ahí el F1-macro |
| 3:30 | 1:00 | 5 | Particiones y sesgo de fondo | Tomás | Particiones fijas sin fuga (0 casi duplicados); el fondo de laboratorio es un riesgo y se midió con segmentación clásica |
| 4:30 | 0:30 | 6 | Preprocesamiento | Tomás | El mismo preprocesamiento en entrenamiento, Colab y app; 100 % de predicciones iguales |
| 5:00 | 1:00 | 7 | Arquitectura, pérdida y métrica [Oblig. 4] | Juan Pablo | Por qué MobileNetV3, CE con smoothing y F1-macro |
| 6:00 | 1:00 | 8 | E1 a E3 | Juan Pablo | Cinco modelos con la misma partición; E1 gana en arquitectura y en pérdida |
| 7:00 | 0:45 | 9 | Curvas [Oblig. 5] | Juan Pablo | Descongelar la red dispara el F1; entrenamiento y validación terminan juntos, sin sobreajuste |
| 7:45 | 1:15 | 10 | Prueba [Oblig. 6] | Juan Pablo | F1 0,9963, 18 errores de 8.148; los errores están entre manchas de maíz parecidas |
| 9:00 | 1:00 | 11 | Fuera del laboratorio (E4 y E5) | Juan Pablo | Sin fondo el F1 baja a 0,79 y en fotos de campo acierta 34,8 %: el 99,8 % vale para fotos tipo laboratorio, no todavía para el campo |
| 10:00 | 1:30 | 12 | ExecuTorch e INT8 [Oblig. 7] | Lee | Flujo de exportación; calibrar con las 38 clases quitó un 34 % de los errores de INT8 |
| 11:30 | 1:30 | 13 | Ganancia medida | Lee | 73,5 % más pequeño, 81 % menos memoria y 2,67× más rápido, perdiendo solo 0,39 puntos de F1 |
| 13:00 | 4:00 | 14 | **Demo en vivo** | Lee y Juanma | El profesor elige imágenes en Colab; el celular con la app pasa de mano en mano |
| 17:00 | 1:00 | 15 | App Android | Juanma | Sin internet: 3,6 ms en un S23 Ultra, 101 y 136 ms en un Redmi 12 y un Redmi 10 de 4 GB, y 303 ms en un Moto e13 de 2 GB |
| 18:00 | 0:45 | 16 | Repositorio [Oblig. 8] | Juanma | Todo reproducible: código, notebooks, cada número con su archivo |
| 18:45 | 0:45 | 17 | Conclusiones | Juanma | La respuesta es sí en laboratorio; en campo cae (E4 y E5) y el siguiente paso es entrenar con fotos de campo |
| 19:30 | 0:30 | 18 | Gracias | Todos | QR finales; margen para el cierre |

Los anexos (matriz de confusión, distribución de clases, curvas de los cinco experimentos, benchmark, Q02 frente a Q03, matriz de confusión sin fondo de E4 y capturas de velocidad en cada celular) no se presentan: se abren solo si el profesor pregunta.

## Protocolo de la demostración

**Antes de empezar la presentación (15 minutos antes):**
1. Abrir el notebook 00 en Colab desde el QR o el README y elegir **Entorno de ejecución > Ejecutar todo**.
   - En Colab tarda unos 3 a 4 minutos: clona el repositorio (unos 100 MB), instala `executorch==1.5.1` y ejecuta todas las secciones. En un computador local, la ejecución completa tardó 111 s.
   - No se entrena nada: se usan los modelos ya publicados en `models/release/`.
2. Bajar hasta la sección 13, "Prueba en vivo", y pulsar una vez "Imagen al azar" para comprobar que responde.
3. Dejar esa pestaña abierta en el computador que se proyecta.
4. Tener los dos celulares con la app abierta y con fotos en la galería (álbum `PruebasCultivos` y algunas fotos de internet).

**Durante la demostración (4:00):**
1. Lee explica en una frase qué hace cada botón (unos 20 s).
2. El profesor usa "Imagen al azar", escoge un número o pide "10 al azar".
3. Si quiere, sube una foto con "Subir foto".
4. Mientras tanto, Juanma le pasa el Moto e13 con la app: el profesor toma o elige una foto y ve el diagnóstico sin internet.
5. A los 4:00 se cierra con el marcador de aciertos y se pasa a la diapositiva 15.

**Si falla la red o Colab:** la app del celular funciona sin conexión. El notebook guardado en el repositorio también muestra las salidas de la última ejecución.

## Ensayo (10 de diciembre)

- [ ] Cada uno ensaya su bloque con cronómetro: Juanma 2:30 + 3:00, Tomás 2:30, Juan Pablo 5:00, Lee 3:00, demostración 4:00.
- [ ] Ensayo completo de punta a punta, con alguien externo haciendo de profesor en la sección 13, desde un computador que no sea del grupo.
- [ ] Revisar el PDF en el proyector o la pantalla del salón: contraste de las figuras y tamaño de los QR.
- [ ] Cada responsable revisa los números de sus diapositivas contra `docs/EXPERIMENTOS.md`. Si algo cambia se edita `presentacion.tex`, se recompila y se actualiza el notebook 00 (regla de `AGENTS.md`, sección 4).

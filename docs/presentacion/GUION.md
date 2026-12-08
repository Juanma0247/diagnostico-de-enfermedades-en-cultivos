# Guion de la presentación

Sustentación: viernes 11 de diciembre de 2026. Los 8 puntos que el profesor pide de forma explícita están marcados como **[Obligatorio N]**. Duración sugerida: 15 minutos más la evaluación en vivo. Integra: Juanma. Cada responsable prepara sus diapositivas y las sube a `docs/presentacion/` (o al archivo compartido del grupo, con el enlace aquí).

| # | Diapositiva | Contenido | Fuente en el repositorio | Responsable |
| --- | --- | --- | --- | --- |
| 1 | Portada | Título, Grupo 4, integrantes, curso, fecha | | Juanma |
| 2 | **[Obligatorio 1] Planteamiento del problema** | Pérdidas por plagas (Savary et al.: 17 a 30 % según cultivo), ~100.000 familias paperas en Colombia, diagnóstico lento y sin conectividad; pregunta de trabajo | `docs/informe/proyecto.pdf`, sección 1 | Juanma |
| 3 | **[Obligatorio 2] Justificación de la tarea** | Clasificación: se ajusta al uso real, hay etiquetas por imagen, es viable en el celular (sin NMS ni máscaras). La segmentación clásica se usa como preprocesamiento en E4 | sección 3 del informe | Juanma |
| 4 | **[Obligatorio 3] Base de datos** | PlantVillage: 54.305 imágenes, 14 cultivos, 38 clases; desbalance; partición 70/15/15 agrupada por hoja; sesgo de fondo y brecha de dominio; PlantDoc para campo | `reports/eda/class_distribution.png`, `samples.png`, `summary.json` | Tomás |
| 5 | **[Obligatorio 4] Arquitectura, pérdida y métricas** | MobileNetV3-Large (vs MobileNetV2 y ResNet-18), CE con label smoothing (vs Focal y CE ponderada), F1-macro (+ exactitud, exactitud por clase, top-3, matriz de confusión). Tabla de E1-E3 | `docs/EXPERIMENTOS.md` | Juan Pablo |
| 6 | **[Obligatorio 5] Curvas de entrenamiento** | Pérdida train vs valid y F1 train vs valid, con la línea de descongelamiento | `reports/metrics/<final>/curves.png` | Juan Pablo |
| 7 | **[Obligatorio 6] Rendimiento en prueba** | Métricas en prueba, matriz de confusión, confusiones más frecuentes, ejemplos de errores. Si hay: E4 (sin fondo) y E5 (PlantDoc) | `reports/metrics/<final>/test_*` | Juan Pablo |
| 8 | **[Obligatorio 7] Ganancia con ExecuTorch** | Tabla PyTorch vs ExecuTorch FP32 vs INT8: tamaño, memoria pico, latencia (media ± desviación), F1 y concordancia. Flujo `torch.export → XNNPACK → .pte` | `reports/benchmark/<final>.json`, Tabla 4 de `docs/EXPERIMENTOS.md` | Lee |
| 9 | Demo en vivo: Google Colab | Abrir el notebook 00 en Colab, ejecutar todo e ir a la sección 13: el profesor pulsa "Imagen al azar", escoge un número o pide 10 al azar; el `.pte` de la app clasifica y el marcador suma aciertos | `notebooks/00_presentacion.ipynb` | Lee y Juanma |
| 10 | Valor agregado: app Android | Video o demo en vivo sin conexión, tiempo de inferencia en un celular de gama media | `android/`, release beta | Juanma |
| 11 | **[Obligatorio 8] Repositorio de GitHub** | Enlace, estructura, cómo reproducir en 4 comandos, QR | `README.md` | Juanma |
| 12 | Proyección | Fases del producto: robustez en campo, cultivos colombianos (café, papa, plátano, cacao), recomendaciones validadas, lanzamiento | `ROADMAP.md` | Juanma |
| 13 | Conclusiones y limitaciones | Respuesta a la pregunta de trabajo, qué funcionó, qué no, qué sigue | | Todos |

## Ensayo (10 de diciembre)

- [ ] Tomar 15 imágenes aleatorias de `splits/test.csv` (o del dataset de prueba en Hugging Face) y clasificarlas en la sección 13 del notebook 00 en Colab desde un computador que no sea del grupo.
- [ ] Tener a mano una imagen de cada clase en el celular por si falla la red; la app funciona sin conexión.
- [ ] Cronometrar la presentación completa.

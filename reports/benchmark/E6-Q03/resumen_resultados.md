# Resultados experimentales LEE-04

## Modelo

- Arquitectura: MobileNetV3-Large.
- Experimento de entrenamiento: E1.
- Cuantización seleccionada: E6-Q03.
- Método: PTQ INT8 con PT2E y XNNPACK.
- Calibración: 512 imágenes de TRAIN.
- Cobertura: 38 clases.
- Semilla de calibración: 42.

## Protocolo

- Entorno: Google Colab CPU x86_64.
- PyTorch: 2.14.1+cpu.
- ExecuTorch: 1.5.1+cpu.
- Hilos PyTorch: 2.
- Calentamiento: 10 inferencias.
- Medición de latencia: 200 inferencias.
- Partición TEST: 8148 imágenes.
- Commit: 44efac60adb1b1848997568539e99bfe81bbd622.

## Tabla 4. Comparación de eficiencia

| Modelo | Tamano (MiB) | Memoria pico incremental (MiB) | Latencia media (ms) | Desviacion estandar (ms) | F1 macro |
| --- | --- | --- | --- | --- | --- |
| PyTorch | 16.41 | 56.05 | 22.82 | 5.57 | 0.996343 |
| ExecuTorch FP32 | 16.23 | 33.53 | 12.20 | 3.11 | 0.996343 |
| ExecuTorch INT8 Q03 | 4.34 | 10.68 | 8.56 | 0.79 | 0.992439 |

## Resultados de INT8 Q03

- Exactitud TEST: 99.386352%.
- F1 macro TEST: 0.99243860.
- Concordancia Top-1: 99.472263%.
- Reducción de tamaño: 73.5266%.
- Reducción de memoria: 80.9464%.
- Reducción de latencia: 62.4909%.
- Factor de aceleración: 2.6660x.
- Pérdida de F1 macro: 0.390463 pp.
- Criterios experimentales cumplidos: 6/6.

## Decisión

Se selecciona ExecuTorch INT8 E6-Q03 para integración
en Android y FP32 como candidato para inferencia web.

## Limitaciones

- Mediciones realizadas en CPU x86_64, no en Android.
- Memoria reportada como RSS pico incremental.
- Latencia sin preprocesamiento de imágenes.
- Hilos efectivos de XNNPACK no verificados.
- Baja concordancia Top-3 observada en VALID.
- Diferencias individuales de confianza en INT8.
- Sin validación independiente sobre imágenes de campo.
- La comparación Q02/Q03 cambia simultáneamente
  cantidad y distribución de calibración.
- Despliegue web y validación Android pendientes.

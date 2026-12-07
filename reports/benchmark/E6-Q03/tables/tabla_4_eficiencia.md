## Tabla 4. Comparación de eficiencia

| Modelo | Tamano (MiB) | Memoria pico incremental (MiB) | Latencia media (ms) | Desviacion estandar (ms) | F1 macro |
| --- | --- | --- | --- | --- | --- |
| PyTorch | 16.41 | 56.05 | 22.82 | 5.57 | 0.996343 |
| ExecuTorch FP32 | 16.23 | 33.53 | 12.20 | 3.11 | 0.996343 |
| ExecuTorch INT8 Q03 | 4.34 | 10.68 | 8.56 | 0.79 | 0.992439 |

Benchmark en CPU x86_64 de Google Colab. TEST: 8148 imágenes, 38 clases. 10 inferencias de calentamiento y 200 mediciones de latencia por modelo. Memoria pico incremental RSS.
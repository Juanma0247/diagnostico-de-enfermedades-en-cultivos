# Validación funcional en Windows — E1 / E6-Q03

## Objetivo

Verificar la carga y ejecución de los modelos definitivos
MobileNetV3-Large del proyecto de diagnóstico de enfermedades
en cultivos.

## Modelos evaluados

- PyTorch: e1_mnv3_ce.pt
- ExecuTorch FP32: e1_mnv3_ce_fp32.pte
- ExecuTorch INT8: e1_mnv3_ce_int8.pte
- Modelo para integración Android: android.pte

La cuantización seleccionada corresponde a E6-Q03, con
512 imágenes de calibración balanceadas entre las 38 clases.

## Entorno

- Windows x86_64.
- Python 3.10.11.
- PyTorch 2.14.1+cpu.
- ExecuTorch 1.5.1.
- Dos hilos configurados para PyTorch.
- Entrada RGB float32 de dimensiones 1 x 3 x 224 x 224.
- Salida de 38 logits.

## Resultados

| Control | Resultado |
|---|---:|
| Modelos cargados | 4/4 |
| Entradas sintéticas | 100 |
| Imágenes reales de ejemplo | 8 |
| Inferencias | 432/432 |
| Logits finitos | 16416/16416 |
| Criterios funcionales aprobados | 19/19 |
| PyTorch-FP32 Top-1 | 108/108 |
| PyTorch-FP32 allclose | 108/108 |
| INT8-Android PTE igualdad exacta | 108/108 |
| INT8-Android PTE error máximo | 0 |

## Organización

- environment/: entorno y versiones.
- loading/: informe de carga de modelos.
- synthetic/: resultados de entradas sintéticas.
- real_images/: resultados de imágenes de ejemplo.
- consolidated/: informe funcional definitivo.
- scripts/: scripts originales de validación.
- publication_manifest.csv: integridad SHA-256.

## Reproducibilidad

Los scripts se conservan tal como fueron ejecutados.
Antes de reutilizarlos, revisar sus argumentos y rutas
de entrada y salida, adaptándolos al entorno local.

Las imágenes de ejemplo proceden de notebooks/assets/examples
del repositorio. Los modelos se encuentran en models/release.

Los archivos NPZ contienen los logits originales y pueden
cargarse mediante numpy.load con allow_pickle=False.

## Integridad y revisión

Las 23 evidencias originales conservan sus hashes SHA-256.
No se detectaron posibles credenciales mediante el análisis
automático aplicado.

Se conservaron dos rutas absolutas del entorno virtual de
Python. Tres hallazgos adicionales fueron falsos positivos
producidos por el escape de barras invertidas en JSON.

## Alcance y limitaciones

- Esta validación funcional no sustituye el benchmark oficial.
- Las latencias exploratorias de Windows no constituyen
  mediciones de rendimiento en dispositivos Android.
- Las ocho imágenes de ejemplo no permiten estimar la
  exactitud diagnóstica general ni el desempeño en campo.
- La ejecución de android.pte en Windows no demuestra
  compatibilidad funcional en un dispositivo Android físico.
- La validación física de Android permanece pendiente.
- El benchmark oficial sobre 8148 imágenes TEST se encuentra
  en reports/benchmark/E6-Q03 del repositorio.

Estado: validación funcional Windows aprobada.

# Validacion funcional Windows - LEE-05

## Modelo definitivo

- Experimento: e1_mnv3_ce.
- Arquitectura: MobileNetV3-Large.
- Cuantizacion seleccionada: E6-Q03.
- Calibracion: 512 imagenes, 38 clases.
- Runtime: ExecuTorch 1.5.1.
- Dispositivo de validacion: Windows CPU.

## Resultados consolidados

| Indicador | Resultado |
|---|---:|
| Modelos cargados | 4/4 |
| Entradas sinteticas | 100 |
| Imagenes reales | 8 |
| Inferencias totales | 432 |
| Logits evaluados | 16416 |
| NaN | 0 |
| Inf | 0 |
| Criterios aprobados | 19/19 |
| PyTorch-FP32 Top-1 | 108/108 |
| PyTorch-FP32 allclose | 108/108 |
| INT8-Android igualdad exacta | 108/108 |
| Error maximo INT8-Android | 0 |

## Inferencia con imagenes reales

| Modelo | Aciertos | Latencia media (ms) |
|---|---:|---:|
| PyTorch | 8/8 | 21.0833 |
| FP32 | 8/8 | 8.8570 |
| INT8 Q03 | 8/8 | 6.6462 |
| Android PTE | 8/8 | 6.4693 |

## Decision

Validacion funcional Windows aprobada.

El archivo android.pte es identico al modelo INT8 Q03
seleccionado y reproduce exactamente sus salidas.

SHA-256 Android:

03af31a1ef902658e0e6c09636f0a4b18dc234dca63becff1dd87587934e5713

## Limitaciones

Las ocho imagenes no constituyen una muestra representativa.
Las etiquetas esperadas se obtuvieron de los nombres de archivo.
La prueba sintetica no mide exactitud diagnostica.
La cuantizacion modifica las predicciones secundarias.
Las latencias Windows son complementarias y no sustituyen
el benchmark oficial de Colab sobre 8148 imagenes TEST.
La ejecucion en un dispositivo Android y la equivalencia
de su preprocesamiento permanecen pendientes.

## Siguiente etapa

W66.7 - Documentacion de la entrega definitiva.

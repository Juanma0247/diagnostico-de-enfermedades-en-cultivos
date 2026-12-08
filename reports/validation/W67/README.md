# W67 - Validacion independiente de Gradio E1 FP32

Fecha: 2026-12-08.
Responsable: Lee.
Asignacion: LEE-02.

## Objetivo

Validar la aplicacion Gradio E1 FP32 en un entorno Windows CPU independiente.

## Entorno validado

| Componente | Version |
| --- | --- |
| Python | 3.10.11 |
| PyTorch | 2.14.1+cpu |
| ExecuTorch | 1.5.1+cpu |
| NumPy | 2.2.6 |
| Pillow | 12.3.0 |
| Gradio | 6.33.0 |
| pip | 23.0.1 |

## Resultados

| Control | Resultado |
| --- | ---: |
| Wheels verificados | 83 |
| Dependencias bloqueadas | 83 |
| Distribuciones instaladas | 84 |
| Informes historicos | 9/9 |
| Evidencias secundarias Gradio | 9/9 |
| Evidencias consolidadas | 27/27 |
| Controles runtime | 21/21 |
| Controles carga del modelo | 19/19 |
| Controles equivalencia | 16/16 |
| Controles Gradio automatizados | 16/16 |
| Controles navegador manuales | 14/14 |
| Controles finales | 16/16 |
| Inferencias sinteticas | 100 |
| Inferencias reales de referencia | 8 |
| Inferencias callback Gradio | 8 |
| Inferencias verificadas | 116 |
| Logits verificados | 4408 |
| Comparaciones exactas | 4/4 |
| Logits exactos callback | 304/304 |
| Excepciones documentadas | 3 |
| Errores de integridad pendientes | 0 |
| Advertencias pendientes | 0 |
| pip check | PASS |

Estado: INDEPENDENT_ENVIRONMENT_CONSOLIDATED.

Calificacion: WITH_DOCUMENTED_EXCEPTIONS.

## Metodologia

1. Resolucion y verificacion SHA-256 de dependencias.
2. Construccion aislada del wheel ANTLR.
3. Instalacion offline de 83 wheels.
4. Auditoria de integridad del entorno.
5. Validacion del runtime CPU.
6. Carga del modelo E1 FP32 y sus 38 clases.
7. Equivalencia numerica con referencias W66 y W67.
8. Validacion automatizada y manual de Gradio.
9. Consolidacion de resultados.

Entrada: tensor RGB float32 de dimensiones 1 x 3 x 224 x 224.
Salida: 38 logits. La normalizacion ImageNet esta integrada en el modelo.

## Evidencias

- [Informe final](consolidated/W67.6.4.5.7_completion.json).
- [Manifiesto historico](consolidated/W67.6.4_final_evidence_manifest.csv).
- [Inventario del entorno](consolidated/W67.6.4_final_environment_inventory.json).
- [Controles finales](consolidated/W67.6.4.5.7_final_checks.json).
- [Lock offline](requirements/requirements-offline-lock.txt).
- [Consolidador historico](scripts/W67.6.4.5.7_consolidation_v3.ps1).
- [Manifiesto de publicacion](publication_manifest.csv).

## Reproducibilidad

El lock corresponde a Windows x86_64, Python 3.10.11 y CPU.
Requiere los 83 wheels originales, almacenados fuera del repositorio.
Los seis entregables originales conservan sus hashes SHA-256.
El manifiesto de publicacion utiliza rutas relativas al repositorio.

Ejemplo de instalacion desde la raiz del repositorio:

```powershell
python -m pip install --no-index --find-links $Wheelhouse --only-binary :all: --require-hashes -r reports/validation/W67/requirements/requirements-offline-lock.txt
python -m pip check
```

Wheelhouse debe apuntar al directorio local de wheels verificados.
La instalacion requiere un entorno virtual independiente.

Ejecucion local, con el modelo y las clases preparados:

```powershell
python space/app.py
```

## Limitaciones

- Las 116 inferencias corresponden a pruebas automatizadas.
- Se reutilizaron las mismas ocho imagenes reales.
- Los 14 controles manuales fueron confirmados por el usuario.
- Las inferencias manuales no se incluyen en el total.
- Se reutilizaron cuatro capturas historicas, sin nuevas capturas.
- Las tres excepciones corresponden a NumPy y ANTLR.
- No se publican las 27 evidencias historicas completas.
- El consolidador contiene rutas absolutas locales.
- El wheelhouse no se incluye en GitHub.
- Estas pruebas no sustituyen el benchmark TEST.
- No se valida generalizacion a fotografias de campo.
- No se valida Android fisico ni Hugging Face Linux.
- El despliegue publico sigue pendiente.
- El Static Space no ejecuta directamente ExecuTorch.

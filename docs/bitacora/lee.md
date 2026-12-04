# Bitácora de George Lee Yucra Castro

- GitHub: `gyucra-prog`
- Rol: **Exportación y nube**
- Responsabilidades: ExecuTorch (FP32 e INT8), benchmark de memoria y latencia, Hugging Face Space.
- Tareas detalladas: [GUIA.md](../../GUIA.md).

Cada sesión de trabajo agrega una entrada **arriba** de la lista (la más reciente primero), con el formato de `AGENTS.md`, sección 4.

## Entradas

### 2026-12-03 · Validación de entornos y configuración de Hugging Face
- Hecho: configuración y validación de los entornos Windows (Python 3.10.11) y Google Colab (Python 3.13.18). Instalación de las dependencias de exportación, validación funcional de ExecuTorch 1.5.1, comprobación de integridad SHA-256 y prueba local de la aplicación Gradio. Creación y clonación de un Static Space público en Hugging Face.
- Archivos: `docs/DECISIONES.md`, `docs/bitacora/lee.md`. Se prepararon localmente `space/model.pte` y `space/classes.json`. Los cambios de `space/requirements.txt` quedaron guardados temporalmente mediante git stash.
- Resultados: 10/10 paquetes principales importados correctamente en ambos entornos; pip check sin conflictos; 4/4 hashes SHA-256 coincidentes; 3/3 modelos PTE ejecutados correctamente en Windows y Colab. Tamaños de línea base: PyTorch 16.4030 MiB, FP32 16.2315 MiB e INT8 4.3435 MiB. Reducción INT8 frente a FP32 del 73.24 %. Salida de 38 clases y valores finitos. Prueba integral de Gradio correcta con entrada sintética y latencia puntual de 9.3 ms, no correspondiente al benchmark oficial. Servidor Gradio iniciado correctamente en Windows. Space: https://huggingface.co/spaces/GL33/diagnostico-cultivos-proyecto
- Problemas: la creación de un Space Gradio devolvió HTTP 402 por restricción de suscripción PRO. Se creó un Static Space gratuito, que no ejecuta directamente el runtime nativo de ExecuTorch. La inferencia online sigue pendiente. FP32 e INT8 produjeron clases diferentes ante una entrada sintética; esto no permite determinar precisión diagnóstica. Se corrigió un problema de codificación UTF-8 en DECISIONES.md.
- Siguiente: actualizar el estado global y registrar las pruebas preliminares; cerrar LEE-01 mediante commit y push. Evaluar una solución para la demostración online en LEE-02. La exportación definitiva depende del modelo E1 de Juan Pablo.

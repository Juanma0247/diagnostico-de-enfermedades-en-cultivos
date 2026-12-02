# Proyección del producto

El proyecto del curso termina el 11 de diciembre de 2026 con una app beta. Este documento describe cómo convertirla en una herramienta que pequeños productores colombianos usen en campo, sin conexión, para identificar enfermedades en sus cultivos y saber qué hacer, dependiendo cada vez menos de una visita de un especialista.

## Visión

Un productor toma una foto de una hoja en su finca, sin señal, y en menos de un segundo recibe: qué cultivo y qué problema es probable, qué tan seguro está el modelo, qué hacer hoy y cuándo debe buscar a un agrónomo o reportar al ICA. La app aprende de las fotos que los usuarios deciden compartir y cubre cada año más cultivos y enfermedades relevantes para Colombia.

## Usuarios

- **Pequeño productor** (papa, café, plátano, cacao, frutales, hortalizas): celular Android de gama media o baja, conectividad intermitente, poco tiempo, lectura variable. Necesita respuestas cortas, en español claro, con voz y pictogramas.
- **Técnico o extensionista agropecuario** (UMATA, cooperativas, gremios): atiende muchas fincas; le sirve el historial, la ubicación de los casos y exportar reportes.
- **Entidades** (ICA, AGROSAVIA, gremios): les sirve un mapa agregado y anónimo de brotes para alertas tempranas.

## Fases

### Fase 0. Beta del curso (diciembre de 2026)

- 14 cultivos y 38 clases de PlantVillage, MobileNetV3 con ExecuTorch, app Android sin conexión, Space en Hugging Face.
- Meta técnica: F1-macro ≥ 0,95 en prueba, menos de 300 ms por foto en gama media, modelo de menos de 20 MB.
- Limitación conocida: entrenado con fotos de laboratorio; el rendimiento en campo es menor (lo medimos con PlantDoc).

### Fase 1. Robustez en campo (primer trimestre de 2027)

- **Fotos reales colombianas**: campaña de recolección con productores y estudiantes (consentimiento informado, etiquetado validado por agrónomos). Meta inicial: 5.000 fotos de campo de papa, tomate y maíz.
- **Entrenamiento mixto** PlantVillage + PlantDoc + fotos propias, con aumento de datos agresivo (fondos reales, sombra, desenfoque) y segmentación de la hoja antes de clasificar.
- **"No sé" honesto**: clase de rechazo (no es una hoja, cultivo no soportado, foto borrosa) y umbral de confianza calibrado, para que la app no invente un diagnóstico.
- **Guía de captura** en la cámara: encuadre, distancia, luz, una hoja por foto.

### Fase 2. Cultivos de Colombia (2027)

Prioridad por número de familias productoras e impacto de las enfermedades:

| Cultivo | Enfermedades prioritarias | Datos de partida |
| --- | --- | --- |
| Café | Roya, mancha de hierro, ojo de gallo, broca (daño en fruto) | RoCoLe, alianzas con gremios cafeteros |
| Papa | Gota (tizón tardío), tizón temprano, sarna, virus | PlantVillage + fotos propias en Caldas, Boyacá, Nariño, Cundinamarca |
| Plátano y banano | Sigatoka negra, moko, fusarium R4T (reporte obligatorio) | Datasets públicos de sigatoka + fotos propias |
| Cacao | Moniliasis, escoba de bruja, mazorca negra | Fotos propias con asociaciones cacaoteras |
| Aguacate y cítricos | Antracnosis, HLB (reporte obligatorio) | PlantVillage (cítricos) + fotos propias |
| Frijol, maíz, tomate | Antracnosis, roya, tizones, virus | PlantVillage + PlantDoc + fotos propias |

Arquitectura: primero identificar el cultivo y después la enfermedad (modelo jerárquico), para agregar cultivos sin reentrenar todo y para responder "este cultivo aún no está soportado".

### Fase 3. Recomendaciones y tratamientos (2027-2028)

- **Base de conocimiento validada** por agrónomos para cada enfermedad: síntomas que confirman, prácticas culturales, control biológico, productos registrados ante el ICA para ese cultivo (nunca dosis sin respaldo técnico), periodos de carencia y protección personal.
- **Nivel de urgencia**: "vigilar", "actuar esta semana", "llamar a un agrónomo hoy", "reportar al ICA" (enfermedades de control oficial como HLB, fusarium R4T o moko).
- **Seguimiento**: fotos de la misma planta en el tiempo para ver si el tratamiento funciona.
- **Contacto**: directorio de UMATA, ICA y asistencia técnica por municipio, que funcione sin conexión.

### Fase 4. Lanzamiento (2028)

- Publicación en Google Play (y APK directo para quien no tenga cuenta de Google), gratuita para productores.
- **Accesibilidad**: lectura en voz alta, iconos, letra grande, funciona en celulares con 2 GB de RAM y Android 8.
- **Actualizaciones del modelo** descargables cuando haya conexión (el `.pte` es un archivo independiente de la app).
- **Mapa de alertas tempranas** con reportes anónimos y agregados, para productores y entidades.
- **Sostenibilidad**: alianzas con gremios, cooperativas, gobernaciones y programas de extensión; convenio con la universidad para la investigación; financiación por convocatorias (Minciencias, cooperación internacional). El productor no paga.

## Métricas de éxito del producto

- F1-macro en fotos de campo (no solo de laboratorio) por cultivo, medido con datos colombianos.
- Porcentaje de diagnósticos que un agrónomo confirma en una muestra de casos reales.
- Tiempo de inferencia en los celulares más comunes entre usuarios y tamaño de la app.
- Usuarios activos por mes, fotos por usuario y retención a 3 meses.
- Casos de enfermedades de control oficial reportados a tiempo.

## Riesgos y principios

- **Un diagnóstico errado puede costar una cosecha**: la app siempre muestra la confianza, las alternativas probables y cuándo buscar a un especialista. Es una orientación inicial, no un reemplazo del agrónomo.
- **Nunca recomendar productos o dosis** sin validación técnica ni fuera del registro del ICA.
- **Privacidad**: el diagnóstico se hace en el celular; las fotos y la ubicación solo se comparten si el usuario lo acepta, de forma anónima.
- **Sesgo de datos**: medir el rendimiento por región, cultivo y tipo de celular antes de cada versión, y no lanzar un cultivo con datos solo de laboratorio.

## Próximos pasos inmediatos (después de la sustentación)

1. Documentar el rendimiento real de la beta en campo con 100 fotos propias.
2. Contactar a un grupo de agrónomos de la universidad para validar las recomendaciones actuales de `labels/classes.json`.
3. Elegir el primer cultivo colombiano (propuesta: papa o café) y diseñar la recolección de fotos.

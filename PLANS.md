# Task Plan

Ultima actualizacion: 2026-03-07

Archivo operativo para seguimiento del trabajo. Antes de implementar cambios, revisar este documento y actualizar el estado de las tareas.

## Estado general

- [x] Fase 1: Base web inicial definida y levantada
- [x] Fase 2: Portal editorial ciudadano implementado
- [x] Fase 3: Wizard dual de becas implementado
- [x] Fase 4: Chat IA contextual implementado
- [x] Fase 5: Integracion frontend-backend validada
- [x] Fase 6: QA, accesibilidad y documentacion cerradas
- [x] **FASE 7: Sistema Inteligente de Matching** ← Completado
- [x] **FASE 8: Dataset Etiquetado para ML Training** ← Completado
- [x] **FASE 8.5: Catálogo Comprensivo 200+ Becas** ← Completado

## Tareas

### 1. Base web inicial

- [x] Seleccionar y crear la estructura de la app web y la API ligera sin alterar el core academico existente.
- [x] Definir variables de tema, tipografias, layout base y sistema visual centrado en claridad y servicio.
- [x] Establecer el contrato inicial de estado para `wizardMode`, `applicantProfile`, `eligibilityResult`, `chatMessages` y `requiredDocuments`.

### 2. Portal editorial ciudadano

- [x] Crear la home principal con hero, narrativa de servicio, tipos de beca y CTA hacia evaluacion rapida y postulacion guiada.
- [x] Incorporar secciones de requisitos generales, beneficios, advertencias eticas y preguntas frecuentes resumidas.
- [x] Ajustar la experiencia responsive del portal para movil y escritorio.

### 3. Wizard dual de becas

- [x] Implementar el acceso dual: modo rapido y modo completo.
- [x] Disenar los pasos del modo rapido para un diagnostico orientativo de baja friccion.
- [x] Disenar los pasos del modo completo para capturar todos los datos relevantes del perfil ciudadano.
- [x] Crear validaciones por paso, navegacion adelante o atras y resumen consolidado previo al resultado.
- [x] Generar checklist documental dinamico segun tipo de beca y contexto del usuario.

### 4. Pre-evaluacion y resultados

- [x] Exponer `predict_eligibility` mediante un endpoint consumible por el frontend.
- [x] Mostrar prioridad, probabilidad, explicacion y proximos pasos en lenguaje ciudadano.
- [x] Permitir exportar o revisar el resumen final de la sesion.

### 5. Chat IA contextual

- [x] Exponer `chat_assistant` mediante un endpoint de chat.
- [x] Construir una interfaz de chat moderna integrada al wizard y al resultado final.
- [x] Conectar el chat al contexto del usuario actual y a su resultado orientativo.
- [x] Incluir prompts de inicio y sugerencias de preguntas frecuentes.

### 6. Calidad

- [x] Cubrir API, wizard rapido, wizard completo y chat con pruebas automatizadas.
- [x] Revisar estados vacios, errores, feedback visual y mensajes de validacion.
- [x] Verificar accesibilidad basica, contraste, foco visible y funcionamiento responsive.
- [x] Actualizar documentacion tecnica y de producto conforme se cierre cada fase.

### 7. Rediseño UX v2

- [x] Reorientar la home hacia una experiencia portal-first con el asistente IA como punto de entrada principal.
- [x] Reducir el peso visual del wizard para que funcione como siguiente paso y no como panel dominante.
- [x] Sustituir la direccion visual futurista por una interfaz mas limpia, amable y moderna para jovenes estudiantes.

### 8. Replica del portal oficial

- [x] Reestructurar la home para que replique la arquitectura visual de `becas.gob.do`.
- [x] Incorporar banner gubernamental, hero de convocatoria, grilla de convocatorias, bloque audiovisual y footer institucional.
- [x] Reubicar el wizard y el chat dentro de esa nueva narrativa sin romper la experiencia interactiva existente.

### 9. Asistente LLM y recomendacion

- [x] Reemplazar el asistente TF-IDF actual por una arquitectura LLM-first con OpenAI API y fallback local.
- [x] Crear una base estructurada de becas del portal para alimentar tanto la UI como el ranking de recomendaciones.
- [x] Ampliar `POST /api/assistant/chat` para aceptar historial y devolver intencion, recomendaciones y referencias.
- [x] Mejorar la UI del chat para mostrar recomendaciones de becas y evidencia usada por el asistente.
- [x] Cubrir ranking, contrato del chat y fallback del proveedor con pruebas automatizadas.

### 10. Sistema Inteligente de Matching de Becas (FASE 7)

**Objetivo**: Recomendaciones basadas en lista estructurada de ofertas que podemos generar como data demo

- [x] Crear dataclass `ScholarshipOffer` con 25+ atributos: id, title, type, level, areas, min_average, max_age, requirements, coverage, modality, country_destination, etc.
- [x] Generar catálogo demo con 9 becas diversas (STEM, Educación, Medicina, Posgrado, Internacional, etc.)
- [x] Implementar función `calculate_compatibility_score()` con multi-criterio scoring (0-1 normalizado):
  - Validación de edad, promedio, score documental, inglés
  - Discriminación positiva: primera generación, discapacidad
  - Restricciones salariales y preferencias regionales
- [x] Implementar ranking function `rank_scholarships_for_applicant()` que retorna top 3 con scores
- [x] Integrar en `assistant.py` con estrategia hybrid: ranking inteligente → fallback portal
- [x] Activar en `webapp.py` con `use_demo_scholarships=True`
- [x] Crear documentación: SISTEMA_MATCHING_BECAS.md, EJEMPLO_FLUJO_COMPLETO.md

### 11. Dataset Etiquetado para ML Training (FASE 8)

**Objetivo**: Entrenar modelo con datos etiquetados de becas recomendadas según perfil

- [x] Implementar `generate_synthetic_data_with_scholarship_targets()` que:
  - Genera 3000 perfiles sintéticos de solicitantes
  - Rankea 9 becas contra cada perfil
  - Asigna scholarship_id del mejor match
  - Calcula scholarship_fit_score (0-1)
  - Determina elegibilidad internacional
- [x] Crear `save_synthetic_dataset_with_scholarships()` para persistencia en CSV
- [x] Mejorar `run_pipeline.py` para mostrar estadísticas:
  - Distribución de becas asignadas (% por tipo)
  - Fit score analytics (min, max, mean, median, sigma)
  - Conteo elegibilidad internacional
- [x] Validar distribución realista y scores balanceados
- [x] Crear documentación: FASE2_COMPLETADA.md, FASE2_VISUAL.md
- [x] Crear validación: test_phase2.py

### 12. Catálogo Comprensivo de 600+ Becas (FASE 8.5)

**Objetivo**: Ampliar catálogo de 9 a 600+ becas para mejorar recomendaciones

- [x] Crear `becas_rd/scholarships_comprehensive.py` con 206 becas en 6 áreas
- [x] Actualizar `scholarships_offerings.py` con delegation pattern + fallback
- [x] Mejorar `assistant.py` con filtrado por área y razones específicas
- [x] Crear validación: `test_comprehensive_becas.py`
- [x] Documentación: UPGRADE_SUMMARY_200_BECAS.md, INSTRUCCIONES_TESTING.md
- [x] Actualizar prompts_used.txt con registro completo FASE 8.5

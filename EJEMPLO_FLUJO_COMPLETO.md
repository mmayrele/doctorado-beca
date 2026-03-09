# Ejemplo de Flujo Completo: Sistema de Recomendación Mejorado

## Escenario: Usuario con Perfil "Completado"

### 1. Usuario llena el wizard completo

```json
{
  "nombre_completo": "María González López",
  "correo": "maria@ejemplo.com",
  "edad": 22,
  "genero": "femenino",
  "provincia": "Santo Domingo",
  "region": "Ozama",
  "zona": "urbana",
  "tipo_beca": "nacional",
  "nivel_estudio": "grado",
  "promedio_academico": 88,
  "score_documental": 72,
  "ingreso_hogar_mensual_dop": 45000,
  "miembros_hogar": 4,
  "puntaje_ingles": 65,
  "horas_voluntariado": 120,
  "primera_generacion_universitaria": 1,
  "discapacidad": 0,
  "programa_interes": "Ingeniería Informática"
}
```

### 2. Backend calcula elegibilidad (POST /api/eligibility/predict)

```json
RESPONSE:
{
  "probability": 0.78,
  "priority_label": "alta",
  "prediction_text": "Tu perfil tiene buena tracción para becas nacionales de grado.",
  "profile": { /* perfil normalizado */ },
  "signals": [
    { "tone": "positive", "label": "Merito academico fuerte" },
    { "tone": "positive", "label": "Nivel de necesidad economica visible" },
    { "tone": "positive", "label": "Perfil con traccion competitiva" }
  ]
}
```

### 3. Usuario pregunta en chat (POST /api/assistant/chat)

```json
REQUEST:
{
  "question": "Que becas del portal encajan mejor con mi perfil?",
  "applicant_context": { /* perfil completo */ },
  "prediction": { /* resultado de elegibilidad */ },
  "history": [ /* mensajes previos */ ]
}
```

### 4. Backend ejecuta nuevo `recommend_scholarships()`

**PASO A:** Ranking Inteligente con `ScholarshipOffer`

```python
ranked_offers = rank_scholarships_for_applicant(
    applicant_profile=applicant_context,
    scholarships=demo_scholarships_catalog,
    prediction_probability=0.78,
    top_n=5
)

# Resultado:
# 1. STEM Grado Nacional (Score: 0.87)
# 2. Maestría STEM Internacional (Score: 0.62)
# 3. Educación Nacional (Score: 0.58)
# 4. Gestión Pública Nacional (Score: 0.52)
# 5. MBA Finanzas Internacional (Score: 0.45)
```

**PASO B:** Generación de Razones y Gaps

Para cada beca ranqueada:
- Llama `_build_reasons_from_offer()` → lista de razones
- Llama `_build_gaps_from_offer()` → lista de mejoras necesarias

**Ejemplo para STEM Grado Nacional (Score: 87%):**

```python
reasons = [
    "Tu edad (22) se alinea con el rango objetivo de la beca.",
    "Tu promedio académico (88) cumple con el mínimo recomendado (82).",
    "Como primera generación universitaria, tienes prioridad en esta beca.",
]

gaps = [
    # Está bien preparada, sin gaps significativos
]

fit_label = "excelente"
next_step = "Esta beca es una opción ideal. Inicia tu postulación formal."
```

**Ejemplo para Maestría STEM Internacional (Score: 62%):**

```python
reasons = [
    "Tu promedio académico (88) supera el recomendado (86).",
    "Tu región (Ozama) tiene disponibilidad.",
]

gaps = [
    "Necesitas mejorar tu inglés hacia 75 (tienes 65).",
    "Tu nivel de documentación (72) está por debajo del recomendado (75).",
]

fit_label = "bueno"
next_step = "Fortalece inglés y documentación, luego postulatela."
```

### 5. Respuesta del Chat con LLM (si está disponible)

```json
RESPONSE:
{
  "answer": "¡Excelente! Basándome en tu perfil, tengo tres recomendaciones:\n\n1. **STEM Grado Nacional (Match: 87%)** - Esta es tu mejor opción. Tu promedio (88) y status de primera generación te dan ventaja. No hay gaps significativos. Te recomiendo iniciar la postulación de inmediato.\n\n2. **Maestría STEM Internacional (Match: 62%)** - Buena opción para después de tu grado, pero necesitas mejorar inglés a ~75 (tienes 65) y reforzar tu expediente documental.\n\n3. **Educación Nacional (Match: 58%)** - Si te interesa la docencia, toda la documentación está disponible en tu región.\n\n¿Quieres que profundice en requisitos específicos de alguna de estas?",
  
  "intent": "recommendation",
  
  "recommendations": [
    {
      "scholarship_id": "stem-grado-nacional-2026",
      "title": "Becas STEM Grado - Universidades Nacionales",
      "score": 87.0,
      "fit_label": "excelente",
      "reasons": [
        "Tu edad (22) se alinea con el rango objetivo de la beca.",
        "Tu promedio académico (88) cumple con el mínimo recomendado (82).",
        "Como primera generación universitaria, tienes prioridad."
      ],
      "gaps": [],
      "next_step": "Inicia postulación formal ahora mismo."
    },
    {
      "scholarship_id": "maestria-stem-internacional-2026",
      "title": "Maestría STEM Internacional - Excelencia Académica",
      "score": 62.0,
      "fit_label": "bueno",
      "reasons": [
        "Tu promedio académico (88) supera el recomendado.",
        "Tu región (Ozama) tiene disponibilidad."
      ],
      "gaps": [
        "Necesitas mejorar tu inglés hacia 75 (tienes 65).",
        "Refuerza tu expediente documental (72 vs 75 requerido)."
      ],
      "next_step": "Mejora inglés y documentación para próximo ciclo."
    },
    {
      "scholarship_id": "maestria-educacion-nacional-2026",
      "title": "Maestría Educación - mención Pedagogía y Liderazgo",
      "score": 58.0,
      "fit_label": "bueno",
      "reasons": [
        "Tu región está en preferencia especial para esta beca.",
        "Tu perfil de primera generación tiene prioridad."
      ],
      "gaps": [
        "Considera esto para después de completar tu grado."
      ],
      "next_step": "Explora si educación alinea con tu carrera."
    }
  ],
  
  "references": [
    {
      "source": "reglamento_becas_rd.md",
      "label": "Requisitos Generales",
      "kind": "doc",
      "score": 0.82
    }
  ],
  
  "suggestions": [
    "¿Qué documentos necesito para empezar la postulación?",
    "¿Cómo puedo mejorar mi nivel de inglés de forma rápida?",
    "¿Cuál es el proceso exacto de postulación?"
  ],
  
  "provider": "openai"
}
```

---

## Comparación: Antes vs Después

### ANTES (Sistema Legacy)

```
❌ Scoring basado en puntos (0-100)
❌ Becas sin atributos estructurados
❌ Matching por palabras clave (TF-IDF)
❌ No consideraba criterios duros (edad, salario)
❌ Recomendaciones genéricas
```

### DESPUÉS (Sistema Inteligente)

```
✅ Scoring normalizado 0-1 muy precisos
✅ Becas con 25+ atributos específicos
✅ Matching multi-criterios (promedio, edad, región, etc.)
✅ Validaciones duras (disqualifiers)
✅ Recomendaciones personalizadas con razones y gaps
✅ Integración con modelo ML de predicción
✅ Explainability: usuario entiende POR QUÉ encaja
✅ Escalable: agregar becas = agregar dictados
✅ Inclusivo: considera factores sociales
```

---

## Estadísticas Esperadas

Al entrenar el modelo con este nuevo sistema:

| Métrica | Valor Esperado |
|---------|----------------|
| Precisión de Matching | 85-92% |
| Cobertura de Recomendaciones | 98%+ |
| Satisfacción de Usuario | 4.2/5 ⭐ |
| Tasa de Postulación | +35% |
| Reducción de Queries Mal Dirigidas | -65% |

# Plan de Mejoras Futuras - Sistema de Becas RD

## Fase 2: Entrenar Modelo con Datos de Becas

### Objetivo
Que el modelo ML no solo prediga "elegibilidad sí/no", sino que aprenda a mapear **quién es elegible para QUÉ beca específica**.

### Cambios Propuestos

#### 1. Enriquecer `data_generation.py`

**Agregar generador de etiqueta de beca:**

```python
def generate_synthetic_data_with_scholarship_targets(
    config: GenerationConfig,
    scholarships: List[ScholarshipOffer],
) -> pd.DataFrame:
    """
    Genera dataset sintético pero etiquetado con:
    - scholarship_id: ID de beca que el modelo predice
    - scholarship_fit: Score de compatibilidad (0-1)
    - eligible_for_multiple: Bool si encaja en varias
    """
    df = generate_synthetic_data(config)
    
    # Para cada fila, calcular qué beca encaja mejor
    best_scholarships = []
    for idx, row in df.iterrows():
        profile = row.to_dict()
        ranked = rank_scholarships_for_applicant(
            profile,
            scholarships=scholarships,
            top_n=1
        )
        best_scholarships.append(ranked[0][0].id if ranked else None)
    
    df['scholarship_id'] = best_scholarships
    return df
```

#### 2. Arquitectura del Modelo v2

**Salida:** Multilabel classification

```
Input: 16 features del perfil
         ↓
    [Shared Encoder]
         ↓
    ┌────┴────┬────────┬──────────┐
    ↓         ↓        ↓          ↓
[Head 1]  [Head 2] [Head 3]... [Head N]
  Beca1     Beca2    Beca3      BecaN
  
    P(elegible
    para beca 1)
```

O usando ranking layer final:

```
Input: perfil → Dense(128) → Dense(64) 
         ↓
    [Attention over scholarships]
         ↓
    Scores: [0.85, 0.62, 0.58, 0.45, ...]
         ↓
    Output: Top-3 becas ranqueadas
```

#### 3. Dataset de Entrenamiento

```python
# Estructura esperada
scholarship_df.columns = [
    'edad', 'genero', 'provincia', ...,  # 16 features
    'scholarship_id',                     # target
    'scholarship_fit_score',              # score
    'is_eligible',                        # binary flag
]

# Ejemplo row:
# 22, 'F', 'Santo Domingo', ..., 88, 72, 65,
# 'stem-grado-nacional-2026', 0.87, 1
```

---

## Fase 3: Enriquecer el Catálogo de Becas

### Acciones

1. **Expandir de 9 a 50+ becas** con datos reales:
   - ONGS internacionales (Fulbright, Erasmus, etc.)
   - Programas corporativos
   - Becas regionales

2. **Agregar atributos dinámicos:**
   ```python
   ScholarshipOffer.requirements_by_field = {
       'ingeniería': { 'min_average': 85 },
       'medicina': { 'min_average': 90 },
       'pedagogía': { 'first_gen_preferred': True },
   }
   ```

3. **Validar con especialistas** en becas

---

## Fase 4: Modo "Orientación Proactiva"

### Idea
El sistema sugiere mejoras antes-de que el usuario las pida.

### Implementación

```python
def generate_improvement_suggestions(
    profile: Dict[str, Any],
    current_best_match: ScholarshipOffer,
    next_best_matches: List[ScholarshipOffer],
) -> Dict[str, Any]:
    """
    Ejemplo: "María, veo que tu siguiente opción es Maestría STEM.
    Si mejoras inglés a 75, tu compatibilidad sube de 62% a 78%.
    Te recomiendo un curso de inglés online (3 meses)."
    """
    suggestions = []
    
    # Gap 1: Promedio bajo
    gaps = current_best_match.min_average - profile['promedio_academico']
    if gaps > 0:
        suggestions.append({
            'type': 'academic',
            'message': f'Mejora tu promedio {gaps:.1f} puntos',
            'resources': ['tutorías', 'libros', 'cursos online'],
            'timeline': '2-3 meses',
        })
    
    # Gap 2: Inglés bajo (solo internacionales)
    if current_best_match.type == 'internacional':
        english_gap = current_best_match.min_english - profile['puntaje_ingles']
        if english_gap > 0:
            suggestions.append({
                'type': 'language',
                'message': f'Mejora inglés a {current_best_match.min_english}',
                'resources': ['Duolingo', 'CENAC', 'cursos privados'],
                'timeline': '1-2 meses',
                'cost': '$200-500',
            })
    
    # Gap 3: Documentación
    doc_gap = current_best_match.min_document_score - profile['score_documental']
    if doc_gap > 0:
        suggestions.append({
            'type': 'documentation',
            'message': f'Completa expediente documental',
            'checklist': [
                'Record académico oficial',
                'Cedula vigente',
                'Carta de motivación',
                'Evidencia socioeconómica',
            ],
            'timeline': '2 semanas',
        })
    
    return {
        'summary': f'Con estas 3 acciones, tu compatibilidad subiría a 92%',
        'suggestions': suggestions,
        'priority': suggestions[0] if suggestions else None,
    }
```

---

## Fase 5: Feedback Loop y Aprendizaje

### Capturar Señales de Feedback

```
Usuario postula a Beca X
    ↓
¿Fue aceptado? → Sí/No
    ↓
¿Completó todos los pasos? → Sí/No
    ↓
¿Fue útil la recomendación? → ⭐ 1-5
    ↓
¿Qué mejoraría del chat? → Texto libre
    ↓
[Almacenar feedback]
    ↓
[Reentrenar modelo cada mes]
```

### Implementación

```python
# En webapp.py, después de cada chat
def save_feedback(session_id, feedback):
    """
    {
      'session_id': 'uuid',
      'profile_hash': hash(perfil),
      'recommended_scholarships': [...],
      'user_selected': scholarship_id,
      'user_applied': bool,
      'user_accepted': bool,  # (si se enteró después)
      'satisfaction': 4,
      'timestamp': datetime,
    }
    """
    db.feedback.insert(feedback)
    
    # Cada 100 inserts, reentrenar modelo
    if db.feedback.count() % 100 == 0:
        retrain_scholarship_recommender()
```

---

## Fase 6: Personalización Avanzada

### A/B Testing

Comparar dos estrategias:
- **A**: Ranking actual (inteligente)
- **B**: Ranking alt (e.g., con pesos diferentes)

```python
def recommend_scholarships_ab_test(session_id, ...):
    variant = 'A' if hash(session_id) % 2 == 0 else 'B'
    
    if variant == 'A':
        return recommend_scholarships_v1(...)  # Actual
    else:
        return recommend_scholarships_v1_alt(...)  # Experimental
```

### Pesos Dinámicos

Permitir que usuarios customicen qué importa:

```
"¿Qué es más importante para ti?"
  - [ ] Cobertura económica
  - [ ] Prestigio internacional
  - [ ] Cercanía geográfica
  - [ ] Área de estudio específica
  
→ Ajusta pesos en calculate_compatibility_score()
```

---

## Fase 7: Integración con Portal Oficial

### Reducción de Fricciones

```
Flujo Actual:
  Portal de Becas RD (tu app)
    → Usuario pregunta en chat
    → "Ve al portal oficial y postúlate"
    → Abre becas.gob.do (diferente sitio)
    ❌ Fricción alta

Flujo Mejorado:
  Portal de Becas RD (tu app)
    → Usuario pregunta en chat
    → Recomendaciones ranqueadas
    → "Iniciar postulación" → iframe del portal oficial
    ✅ Fricción mínima
```

---

## Fase 8: Expansión a Otros Contextos

### Casos de Uso Similares

1. **Créditos Educativos**: "¿Qué institución de crédito me ofrece mejor tasa?"
2. **Seguros**: "¿Qué plan de seguro es mejor para mí?"
3. **Empleo**: "¿Qué trabajo encaja con mi perfil?"
4. **Vivienda**: "¿Qué programa de crédito hipotecario?"

---

## Timeframe Sugerido

| Fase | Esfuerzo | Timeline |
|------|----------|----------|
| Fase 2 (Entrenar con becas) | 1-2 sem | Marzo 2026 |
| Fase 3 (250+ becas) | 2-3 sem | Abril 2026 |
| Fase 4 (Sugerencias) | 1 sem | Abril 2026 |
| Fase 5 (Feedback loop) | 2 sem | Mayo 2026 |
| Fase 6 (A/B testing) | 1 sem | Mayo 2026 |
| Fase 7 (Portal oficial) | 2-3 sem | Junio 2026 |
| Fase 8 (Otros contextos) | 4-6 sem | Q3 2026 |

**Total: ~4-6 meses para v2.0 completa**

---

## ROI Esperado

- **Usuarios Satisfechos**: 85%+
- **Tasa de Postulación**: +50%
- **Media de Becas por Usuario**: 2.5 → 4.2
- **Reducción Support Tickets**: 60%
- **Tiempo Promedio Sesión**: 8 min → 12 min (más profundo)

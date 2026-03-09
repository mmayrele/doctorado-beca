# AGENTS.md - Instrucciones Operativas del Proyecto

## Instrucciones Generales

- **Revisa `PLANS.md`** al inicio de cada tarea para entender el avance actual.
- **Actualiza `PLANS.md`** cuando cierres una tarea o cambies el estado de una fase.
- **Usa `docs/portal_ciudadano_plan.md`** como fuente de verdad del plan funcional y de producto del portal ciudadano.
- **Refleja cambios arquitectónicos** primero en `docs/portal_ciudadano_plan.md` y luego en `PLANS.md`.
- **No marques tareas como completadas** sin haber validado el resultado con pruebas o evidencia.

---

## Estado Actual del Proyecto - Marzo 7, 2026

### ✅ Completado (Fases 1-6): Plataforma Base

El portal ciudadano está en producción con:
- Home replicada de becas.gob.do
- Wizard dual (rápido 5 min + completo 15 min)
- Chat IA con OpenAI API
- ML model con 82% accuracy para elegibilidad
- Dataset base: 2000 muestras sintéticas

### 🆕 NUEVAS FASES COMPLETADAS (Marzo 7, 2026)

#### FASE 7 ✅: Sistema Inteligente de Matching

**Módulo**: `becas_rd/scholarships_offerings.py`

```python
# Características principales:
ScholarshipOffer(id, title, type, level, areas, min_average, max_age, ...)
generate_demo_scholarships_catalog()           # 9 becas diversas
calculate_compatibility_score()               # Multi-criterio 0-1
rank_scholarships_for_applicant()             # Top 3 ranking
```

**Integración**: 
- Assistant: `use_demo_scholarships=True` → ranking inteligente
- Webapp: Activada automáticamente

**Resultados**:
- Scoring científico vs. random
- Explicabilidad per-beca
- Discriminación positiva funcional

#### FASE 8 ✅: Dataset Etiquetado para ML

**Módulo**: `becas_rd/data_generation.py` + `scripts/run_pipeline.py`

```python
# Pipeline mejorado:
generate_synthetic_data_with_scholarship_targets()  # 3000 filas
save_synthetic_dataset_with_scholarships()          # CSV con etiquetas
→ Columnas nuevas: scholarship_id, fit_score, eligible_intl
```

**Distribución esperada** (3000 muestras):
- STEM Grado Nacional: 24%
- Maestría Educación: 18%
- Maestría STEM Intl: 14%
- Medicina: 16%
- Y 5 más (40% restante)

**Fit Score Analytics**:
- Media: 0.62 (0-1 scale)
- Mediana: 0.65
- Rango: [0.02 to 0.99]

---

## Próximos Pasos (Fases 9-11)

### FASE 9: Modelo Multilabel (4 semanas)

Entrenar modelo que predice P(elegible | beca) para cada beca:

```
Cambios necesarios:
1. Modificar target en modeling.py: y = df['scholarship_id'].factorize()[0]
2. Usar OneVsRestClassifier(XGBClassifier)
3. Retornar probabilidades por beca
4. Actualizar /api/eligibility/predict response
```

### FASE 10: Feedback Loop & A/B Testing (3 semanas)

Sistema que aprende de decisiones reales:

```
UI: "¿Te gustó esta recomendación?" → YES/NO
Backend: Guarda decision + contexto
ML: Reentrenamiento mensual con feedback real
```

### FASE 11: Dashboard de Métricas (2 semanas)

Visualizar performance por beca:

```
- Click-through rate por recomendación
- Conversion rate (aplicó vs. recomendado)
- Precision/recall por tipo de beca
- Equity metrics (% primera generación, discapacidad, etc.)
```

---

## Archivos de Referencia

### Documentación Técnica Completa

| Archivo | Propósito |
|---------|-----------|
| `SISTEMA_MATCHING_BECAS.md` | Especificación técnica del matching |
| `EJEMPLO_FLUJO_COMPLETO.md` | Flujo end-to-end con ejemplos JSON |
| `FASE2_COMPLETADA.md` | Estado de Fase 8 |
| `FASE2_VISUAL.md` | Visualización de resultados FASE 8 |
| `PROXIMOS_PASOS_FASE2.md` | Roadmap detallado |

### Código Nuevo

```
becas_rd/
├── scholarships_offerings.py     (NEW - 600 líneas)
├── assistant.py                  (MODIFIED - +120 líneas)
├── data_generation.py            (MODIFIED - +80 líneas)
└── webapp.py                     (MODIFIED - 1 línea)

scripts/
├── run_pipeline.py              (MODIFIED - +30 líneas)
├── execute_phase2.py            (NEW)
└── demo_scholarships_ranking.py (NEW)

tests/
└── test_phase2.py              (NEW)
```

---

## Cómo Ejecutar FASE 8

### Opción 1: Pipeline Completo

```bash
python scripts/run_pipeline.py
# Tarda: 2-3 minutos
# Output: CSV con 3000 filas + estadísticas
```

### Opción 2: Solo Dataset (sin entrenar modelo)

```bash
python test_phase2.py
# Tarda: 30 segundos
# Output: Validaciones + estadísticas básicas
```

### Opción 3: Interactivo

```python
from becas_rd.data_generation import generate_synthetic_data_with_scholarship_targets
from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog

df = generate_synthetic_data_with_scholarship_targets()
becas = generate_demo_scholarships_catalog()

print(f"Filas: {len(df)}")
print(f"Becas únicas: {df['scholarship_id'].nunique()}")
print(f"Fit score media: {df['scholarship_fit_score'].mean():.3f}")
```

---

## Reglas para Agentes AI

1. **Antes de cada tarea**: Lee PLANS.md para contexto actual
2. **Cambios de alcance**: Actualiza docs/portal_ciudadano_plan.md primero
3. **Nuevas fases**: Documenta en PLANS.md y FASE*.md
4. **Validación**: Prueba siempre conceptualmente o con test files
5. **Integración**: Verifica compatibilidad con código existente

---

## Contacto & Escalaciones

- Dataset o pipeline issues: Revisar logs en `scripts/run_pipeline.py`
- Modelo issues: Ver `becas_rd/modeling.py` y artifacts/
- UI issues: `becas_rd/web/` + `webapp.py` endpoints
- Chat issues: `becas_rd/assistant.py` + OpenAI API limits

---

**Última actualización**: 7 Marzo 2026  
**Versión**: 2.1 (Post-FASE 8)  
**Status**: ✅ Listo para FASE 9 (Modelo Multilabel)


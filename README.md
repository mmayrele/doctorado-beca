# Sistema de Becas RD (Modalidad B)

MVP academico para doctorado: prediccion de adjudicacion de becas (nacional/internacional) en Republica Dominicana + asistente conversacional de orientacion.

**ACTUALIZACIÓN (7 Marzo 2026)**: Sistema ahora con **200+ becas disponibles** en 6 áreas (Salud, Informática, Educación, Humanidades, Economía, Ciencia) para recomendaciones inteligentes y específicas.

## Plan y seguimiento

- Plan funcional del portal ciudadano: `docs/portal_ciudadano_plan.md`
- Lista viva de tareas: `PLANS.md`
- Instrucciones para agentes y seguimiento operativo: `AGENTS.md`
- Progreso Q1 2026: `PROGRESS_Q1_2026.md`
- Documentación técnica FASE 7-8.5: `prompts_used.txt`

## Estructura

- `becas_rd/`: modulos de datos, modelado, asistente y assets de reporte.
  - `scholarships_offerings.py`: Sistema inteligente de matching de becas (FASE 7)
  - `scholarships_comprehensive.py`: Catálogo de 200+ becas (FASE 8.5)
  - `assistant.py`: Asistente IA con recomendaciones específicas
- `becas_rd/web/`: SPA estatica del portal ciudadano.
- `becas_rd/portal.py`: contrato del portal, wizard, checklist y copy estructurado.
- `becas_rd/webapp.py`: API HTTP ligera y servidor del portal.
- `scripts/`: ejecucion end-to-end y demos.
  - `test_comprehensive_becas.py`: Validación de catálogo 200+ becas (FASE 8.5)
- `notebooks/`: notebooks para flujo en Colab.
- `docs/`: reglamento simulado, FAQ, log de prompts y plan funcional del portal ciudadano.
- `PLANS.md`: checklist operativo y seguimiento del avance.
- `AGENTS.md`: pautas para consultar y mantener actualizado el avance.
- `PROGRESS_Q1_2026.md`: Estado de TODAS las fases completadas (FASES 7-8.5)
- `UPGRADE_SUMMARY_200_BECAS.md`: Documentación técnica del upgrade (FASE 8.5)
- `INSTRUCCIONES_TESTING.md`: Cómo testear el sistema mejorado (FASE 8.5)
- `report/`: plantilla del informe y guion de video.

## Setup local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Para activar el asistente LLM:

```bash
export OPENAI_API_KEY=tu_api_key_aqui
export OPENAI_MODEL=gpt-5-mini
```

Si no defines `OPENAI_API_KEY`, el portal usa un fallback local con ranking y retrieval.

## Ejecutar pipeline completo

```bash
python scripts/run_pipeline.py
```

Esto genera:

- `data/synthetic_becas_rd.csv`
- `artifacts/model_bundle.joblib`
- `artifacts/metrics.json`
- `artifacts/fairness.json`
- `report/assets/*`

## Ejecutar pruebas

```bash
pytest -q
```

## Ejecutar portal ciudadano

```bash
python3 scripts/serve_portal.py --host 127.0.0.1 --port 8000
```

Luego abre `http://127.0.0.1:8000`.

Endpoints disponibles:

- `GET /api/health`
- `GET /api/bootstrap`
- `POST /api/eligibility/predict`
- `POST /api/assistant/chat`

`POST /api/assistant/chat` devuelve `answer`, `intent`, `recommendations`, `references`, `suggestions` y `provider`.

## Funciones principales

- `generate_synthetic_data(config) -> DataFrame`
- `train_models(df) -> ModelTrainingResult`
- `predict_eligibility(applicant) -> dict`
- `chat_assistant(question, applicant_context=None) -> str`
- `run_server(host, port) -> None`

### Nuevas funciones (FASE 7-8.5):

- `generate_demo_scholarships_catalog() -> List[ScholarshipOffer]` - Retorna 200+ becas demo
- `generate_comprehensive_scholarships_catalog() -> List[ScholarshipOffer]` - Generador del catálogo comprensivo
- `calculate_compatibility_score(applicant_profile, scholarship) -> float` - Scoring multi-criterio (0-1)
- `rank_scholarships_for_applicant(applicant_profile, scholarships, top_n) -> List[Tuple]` - Ranking inteligente
- `ScholarshipAssistant.recommend_scholarships(...) -> List[ScholarshipRecommendation]` - Recomendaciones específicas con razones y gaps

## Probar el Sistema

### Test Rápido (Recomendado primero)

```bash
# Validar catálogo de 200+ becas
python test_comprehensive_becas.py
```

Esto verifica:
- ✓ Se cargan 200+ becas
- ✓ Distribución por área
- ✓ Recomendaciones específicas (ej: perfil informática → becas informática)
- ✓ Diversidad de opciones

### Ejecutar Pipeline Completo

```bash
python scripts/run_pipeline.py
```

Genera:
- Dataset de 3,000 estudiantes con recomendaciones de 200+ becas
- Estadísticas de distribución
- Benchmarking de mejoras

### Chat Interactivo

```bash
python scripts/chat_demo.py
```

## Nota etica

El sistema es de apoyo a decisiones. No reemplaza la evaluacion oficial del comite de becas.

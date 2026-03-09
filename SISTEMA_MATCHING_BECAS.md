# Sistema de Recomendación de Becas Inteligente

## Resumen de Implementación

Se ha rediseñado completamente el sistema de recomendación de becas para que funcione con un catálogo de oferta de becas estructurado y utilice un motor de matching inteligente que rankea las becas según la compatibilidad con el perfil del postulante.

---

## 📦 Nuevos Componentes

### 1. `becas_rd/scholarships_offerings.py`

**Clases principales:**

#### `ScholarshipOffer` (dataclass)
Estructura para representar una oferta de beca disponible con atributos específicos:

```python
@dataclass
class ScholarshipOffer:
    # Identificadores
    id: str
    title: str
    provider: str
    description: str
    
    # Clasificación
    type: str  # "nacional" | "internacional"
    level: str  # "grado" | "maestria" | "doctorado"
    areas: List[str]  # Carreras/campos de estudio
    keywords: List[str]
    
    # Elegibilidad (criterios duros)
    min_average: float  # Promedio académico mínimo
    max_age: int  # Edad máxima
    min_age: int  # Edad mínima
    min_document_score: float  # Score documental mínimo (0-100)
    min_english: Optional[float]  # Puntaje inglés (si aplica)
    first_gen_preferred: bool  # Preferencia para primera generación
    disability_friendly: bool  # Accesible para personas con discapacidad
    max_salary_dop: Optional[float]  # Ingreso máximo permitido
    
    # Cobertura
    coverage: str  # "completa" | "parcial" | "matrícula"
    estimated_annual_cost_dop: float  # Costo estimado anual
    regions_preferred: List[str]  # Regiones con preferencia (None = todas)
    
    # Estatus
    status: str  # "abierta" | "próxima_a_cerrar" | "cerrada"
    deadline: str  # Fecha límite
    open_since: str  # Cuándo abrió
    slots: int  # Cuántas becas disponibles
    
    # Modalidad
    modality: str  # "presencial" | "virtual" | "mixta"
    country_destination: str  # País destino (para internacionales)
    priorities: List[str]  # Prioridades del programa
```

#### `generate_demo_scholarships_catalog()` → List[ScholarshipOffer]

Genera un catálogo demo de 9 becas representativas:

1. **STEM Grado Nacional** - Carreras STEM en universidades dominicanas
2. **Maestría Gestión Pública Nacional** - Liderazgo en gestión pública
3. **Maestría STEM Internacional** - Excelencia académica en Europa
4. **Doctorado Investigación Internacional** - Investigación con impacto social
5. **Medicina Nacional** - Carreras de salud con compromiso rural
6. **Maestría Educación Nacional** - Formación de maestros
7. **Maestría Agroinnovación Nacional** - Producción sostenible
8. **Doctorado Salud Pública Internacional** - Políticas sanitarias
9. **MBA Finanzas Internacional** - Programas de negocios

#### `calculate_compatibility_score()` → float (0-1)

Calcula compatibilidad entre un perfil y una beca:

```python
def calculate_compatibility_score(
    applicant_profile: Dict[str, Any],
    scholarship: ScholarshipOffer,
    prediction_probability: Optional[float] = None,
) -> float:
```

**Ponderación:**
- Validaciones duras (disqualifiers): edad fuera de rango → score = 0.0
- Promedio académico (25%)
- Score documental (20%)
- Inglés para internacionales (15%)
- Factores especiales: primera generación, discapacidad (15%)
- Restricción de salario (10%)
- Preferencia regional (5%)
- Probabilidad del modelo ML (ajuste final)

**Retorna:** Score entre 0.0 y 1.0 (normalizado entre becas)

#### `rank_scholarships_for_applicant()` → List[tuple]

Rankea becas por compatibilidad:

```python
def rank_scholarships_for_applicant(
    applicant_profile: Dict[str, Any],
    scholarships: List[ScholarshipOffer],
    prediction_probability: Optional[float] = None,
    top_n: int = 3,
) -> List[tuple[ScholarshipOffer, float]]:
```

**Lógica:**
1. Filtra becas cerradas
2. Calcula score de compatibilidad para cada beca
3. Ordena por score descendente
4. Retorna top_n mejores coincidencias

---

## 🧠 Integración en `becas_rd/assistant.py`

### Cambios en `ScholarshipAssistant`

#### `__init__()` mejorado

```python
def __init__(
    self,
    docs_paths: Sequence[str | Path],
    scholarships: Sequence[Dict[str, Any]] | None = None,
    use_demo_scholarships: bool = True,  # NUEVO
    llm_client: Any | None = None,
    model: str | None = None,
):
    ...
    self.use_demo_scholarships = use_demo_scholarships
    self.demo_scholarships: List[ScholarshipOffer] = (
        generate_demo_scholarships_catalog() if use_demo_scholarships else []
    )
```

#### `recommend_scholarships()` rediseñada (2 estrategias)

**Estrategia 1: Ranking Inteligente** (si hay perfil + becas demo disponibles)
- Usa `rank_scholarships_for_applicant()`
- Obtiene scores de compatibilidad (0-1)
- Convierte a formatos internos compatibles
- Genera razones y gaps específicos

**Estrategia 2: Sistema Legacy** (fallback/complemento)
- Usa becas del portal
- Sistema de scoring anterior (puntos basados en criterios)
- Asegura compatibilidad hacia atrás

#### Nuevos métodos helper

```python
def _build_reasons_from_offer() -> List[str]
    # Genera razones explícitas del matching
    
def _build_gaps_from_offer() -> List[str]
    # Genera mejoras necesarias según ScholarshipOffer
```

---

## 🔧 Integración en `becas_rd/webapp.py`

```python
self.assistant = ScholarshipAssistant(
    self.docs_paths,
    scholarships=self.scholarships,
    use_demo_scholarships=True,  # ACTIVA EL NUEVO SISTEMA
)
```

---

## 📊 Ejemplo de Uso

### Input: Perfil de Postulante

```python
applicant = {
    "edad": 22,
    "tipo_beca": "nacional",
    "nivel_estudio": "grado",
    "promedio_academico": 88,
    "score_documental": 72,
    "puntaje_ingles": 65,
    "ingreso_hogar_mensual_dop": 45000,
    "miembros_hogar": 4,
    "primera_generacion_universitaria": 1,
    "region": "Ozama",
}

prediction_probability = 0.75  # Del modelo ML

ranked = rank_scholarships_for_applicant(
    applicant_profile=applicant,
    scholarships=scholarships,
    prediction_probability=prediction_probability,
    top_n=3,
)
```

### Output: Ranking de Becas

```
1. STEM Grado Nacional
   Compatibilidad: 🟢 EXCELENTE FIT (82.5%)
   - Tu promedio (88) supera el mínimo (82)
   - Como primera generación, tienes prioridad
   - Tu región (Ozama) tiene preferencia

2. Maestría STEM Internacional
   Compatibilidad: 🟡 BUEN FIT (68.3%)
   - Necesitas mejorar inglés (65 vs 75 requerido)
   - El nivel de ingresos cumple restricción
   - Perfil académico muy compatible

3. Educación Nacional
   Compatibilidad: 🟠 FIT MODERADO (55.2%)
   - Misma región disponible
   - Especialización en liderazgo educativo
   - Documentación necesita refuerzo
```

---

## 🚀 Característica: Pipeline Híbrido

El nuevo `recommend_scholarships()` combina:

```
┌─────────────────────────────────────┐
│ Perfil del Postulante               │
└──────────────┬──────────────────────┘
               │
               ├─→ [Si hay perfil + becas demo]
               │   ├─→ Ranking Inteligente
               │   ├─→ Scores: 0-1
               │   └─→ Razones + Gaps
               │
               └─→ [Complemento/Fallback]
                   ├─→ Becas del Portal
                   ├─→ Scores: 0-100
                   └─→ Sistema Legacy

               ↓
        ┌─────────────────┐
        │ Top 3 Becas     │
        │ Ranqueadas      │
        └─────────────────┘
```

---

## ✅ Ventajas del Nuevo Sistema

1. **Matching Basado en Datos**: Cada beca tiene atributos explícitos y medibles
2. **Scoring Multi-criterios**: Considera 10+ factores del perfil
3. **Explicabilidad**: Razones claras por qué cada beca encaja
4. **Retroalimentación Constructiva**: Gaps explícitos para mejorar
5. **Integración con ML**: Usa predicción de elegibilidad como factor
6. **Escalable**: Fácil agregar más becas al catálogo
7. **Hacia Atrás Compatible**: Fallback a sistema anterior si es necesario
8. **Regional Awareness**: Considera preferencias geográficas
9. **Inclusivo**: Considera primera generación y discapacidad
10. **Económicamente Consciente**: Valida restricciones de ingresos

---

## 📝 Archivos Modificados/Creados

| Archivo | Estado | Cambios |
|---------|--------|---------|
| `becas_rd/scholarships_offerings.py` | ✅ CREADO | Sistema completo de matching |
| `becas_rd/assistant.py` | ✅ MODIFICADO | Integración 2-estrategias |
| `becas_rd/webapp.py` | ✅ MODIFICADO | Activar uso_demo_scholarships |
| `scripts/demo_scholarships_ranking.py` | ✅ CREADO | Demo interactivo |
| `test_new_matching.py` | ✅ CREADO | Test de validación |

---

## 🔄 Próximos Pasos Sugeridos

1. **Entrenar modelo con datos de becas**: Integrar el catálogo en `data_generation.py`
2. **Feedback loop**: Guardar matching scores para mejorar predicción
3. **Más becas**: Expandir catálogo del demo
4. **Validación A/B**: Comparar scoring nuevo vs legacy
5. **Personalización**: Permitir ajustar pesos de criterios
6. **Histórico**: Persistir recomendaciones por usuario

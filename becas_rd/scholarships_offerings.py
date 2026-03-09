"""
Generador de ofertas de becas demo y módulo de matching.
Las becas contienen atributos de elegibilidad que se usan para rankear recomendaciones
según el perfil del postulante.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import numpy as np


@dataclass
class ScholarshipOffer:
    """Representa una oferta de beca disponible con criterios de elegibilidad."""

    # Identificación (required)
    id: str
    title: str
    provider: str
    description: str

    # Clasificación (required)
    type: str  # nacional | internacional
    level: str  # grado | maestria | doctorado
    areas: List[str]  # carreras / campos de estudio
    keywords: List[str]

    # Cobertura (required)
    coverage: str  # "completa" | "parcial" | "matrícula"

    # Estatus (required)
    status: str  # "abierta" | "próxima_a_cerrar" | "cerrada"
    deadline: str
    open_since: str

    # Modalidad (required)
    modality: str  # "presencial" | "virtual" | "mixta"

    # Elegibilidad (with defaults)
    requirements: Dict[str, Any] = None
    min_average: float = 75.0
    max_age: int = 45
    min_age: int = 17
    min_document_score: float = 50.0
    min_english: Optional[float] = None  # None si no aplica
    first_gen_preferred: bool = False
    disability_friendly: bool = True
    max_salary_dop: Optional[float] = None  # None si sin restricfción
    estimated_annual_cost_dop: float = 0.0
    regions_preferred: List[str] = None  # si None, abierto a todas
    slots: int = 10

    # Ubicación (with defaults)
    country_destination: str = "Republica Dominicana"

    # Prioridades del programa (with defaults)
    priorities: List[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Convierte la oferta a diccionario."""
        return {
            "id": self.id,
            "title": self.title,
            "provider": self.provider,
            "description": self.description,
            "type": self.type,
            "level": self.level,
            "areas": self.areas,
            "keywords": self.keywords,
            "min_average": self.min_average,
            "max_age": self.max_age,
            "min_age": self.min_age,
            "min_document_score": self.min_document_score,
            "min_english": self.min_english,
            "first_gen_preferred": self.first_gen_preferred,
            "disability_friendly": self.disability_friendly,
            "max_salary_dop": self.max_salary_dop,
            "coverage": self.coverage,
            "estimated_annual_cost_dop": self.estimated_annual_cost_dop,
            "regions_preferred": self.regions_preferred or [],
            "status": self.status,
            "deadline": self.deadline,
            "open_since": self.open_since,
            "slots": self.slots,
            "modality": self.modality,
            "country_destination": self.country_destination,
            "priorities": self.priorities or [],
        }


def generate_demo_scholarships_catalog() -> List[ScholarshipOffer]:
    """
    Genera un catálogo amplio de 200+ becas en múltiples áreas.
    NOTA: Esta función ahora delega a generate_comprehensive_scholarships_catalog()
    para mantener compatibilidad backwards.
    """
    # Importar aquí para evitar circular imports
    try:
        from .scholarships_comprehensive import generate_comprehensive_scholarships_catalog
        return generate_comprehensive_scholarships_catalog()
    except ImportError:
        # Fallback a las 9 becas básicas si hay error de importación
        return _get_fallback_scholarships()


def _get_fallback_scholarships() -> List[ScholarshipOffer]:
    """Fallback: retorna 9 becas básicas si la importación falla."""
    return [
        ScholarshipOffer(
            id="stem-grado-nacional-2026",
            title="Becas STEM Grado - Universidades Nacionales",
            provider="Ministerio de Educación Superior",
            description="Programa de becas para estudiantes de grado en carreras de ciencia, tecnología, ingeniería y matemáticas en universidades dominicanas.",
            type="nacional",
            level="grado",
            areas=["ingeniería", "informática", "matemáticas", "física", "química"],
            keywords=["stem", "grado", "ingeniería", "tecnología", "ciencias"],
            min_average=82.0,
            min_document_score=60.0,
            min_english=None,
            max_age=22,
            first_gen_preferred=True,
            disability_friendly=True,
            max_salary_dop=80000.0,
            coverage="completa",
            regions_preferred=["Ozama", "Cibao Norte", "Valdesia"],
            status="abierta",
            deadline="20 de mayo de 2026",
            open_since="15 de marzo de 2026",
            slots=50,
            modality="presencial",
            priorities=["sector productivo", "tecnología", "innovación rural"],
        ),
        ScholarshipOffer(
            id="maestria-gestion-nacional-2026",
            title="Maestría Gestión Pública y Desarrollo Territorial",
            provider="Ministerio de Educación Superior",
            description="Maestrías nacionales para fortalecer liderazgos en gestión pública, políticas territoriales y desarrollo sostenible.",
            type="nacional",
            level="maestria",
            areas=["gestión pública", "desarrollo territorial", "políticas públicas"],
            keywords=["maestría", "gestión", "público", "territorial", "desarrollo"],
            min_average=84.0,
            min_document_score=70.0,
            min_english=None,
            max_age=50,
            first_gen_preferred=False,
            disability_friendly=True,
            max_salary_dop=150000.0,
            coverage="matrícula",
            regions_preferred=None,
            status="abierta",
            deadline="25 de mayo de 2026",
            open_since="10 de marzo de 2026",
            slots=30,
            modality="mixta",
            priorities=["gobierno", "políticas públicas", "sostenibilidad"],
        ),
        ScholarshipOffer(
            id="maestria-stem-internacional-2026",
            title="Maestría STEM Internacional - Excelencia Académica",
            provider="Agencia para el Desarrollo Europeo",
            description="Maestrías en STEM, data science e innovación en universidades de prestigio europeo para candidatos con perfil académico sólido.",
            type="internacional",
            level="maestria",
            areas=["data science", "ingeniería", "tecnología", "sostenibilidad"],
            keywords=["maestría", "internacional", "stem", "datos", "europa"],
            min_average=86.0,
            min_document_score=75.0,
            min_english=75.0,
            max_age=55,
            first_gen_preferred=False,
            disability_friendly=True,
            max_salary_dop=None,
            coverage="completa",
            regions_preferred=None,
            status="abierta",
            deadline="15 de junio de 2026",
            open_since="01 de abril de 2026",
            slots=15,
            modality="presencial",
            country_destination="Europa",
            priorities=["innovación", "investigación", "empleabilidad global"],
        ),
        ScholarshipOffer(
            id="maestria-ingenieria-informatica-2026",
            title="Maestría Ingeniería Informática y Tecnologías Emergentes",
            provider="Instituto Tecnológico Dominicano - Colaboración Internacional",
            description="Maestría especializada en ingeniería informática, sistemas distribuidos, cloud computing, inteligencia artificial y soluciones tecnológicas innovadoras.",
            type="nacional",
            level="maestria",
            areas=["ingeniería informática", "informática", "tecnología", "sistemas"],
            keywords=["maestría", "informática", "ingeniería", "tecnología", "sistemas", "desarrollo"],
            min_average=84.0,
            min_document_score=70.0,
            min_english=70.0,
            max_age=55,
            first_gen_preferred=False,
            disability_friendly=True,
            max_salary_dop=None,
            coverage="parcial",
            regions_preferred=None,
            status="abierta",
            deadline="20 de junio de 2026",
            open_since="05 de abril de 2026",
            slots=25,
            modality="mixta",
            priorities=["innovación tecnológica", "empleabilidad", "transformación digital"],
        ),
        ScholarshipOffer(
            id="doctorado-impacto-internacional-2026",
            title="Doctorado Investigación e Impacto Social",
            provider="Consorcio de Universidades Iberoamericanas",
            description="Doctorados en investigación aplicada con énfasis en solución de problemas socioeconómicos de América Latina.",
            type="internacional",
            level="doctorado",
            areas=["investigación aplicada", "salud", "educación", "medio ambiente"],
            keywords=["doctorado", "investigación", "impacto", "iberoamérica"],
            min_average=88.0,
            min_document_score=80.0,
            min_english=78.0,
            max_age=45,
            first_gen_preferred=False,
            disability_friendly=True,
            max_salary_dop=None,
            coverage="completa",
            regions_preferred=None,
            status="abierta",
            deadline="10 de julio de 2026",
            open_since="15 de abril de 2026",
            slots=8,
            modality="presencial",
            country_destination="Iberoamérica",
            priorities=["investigación", "impacto social", "retorno nacional"],
        ),
        ScholarshipOffer(
            id="grado-medicina-nacional-2026",
            title="Becas Medicina y Ciencias de la Salud",
            provider="Ministerio de Salud Pública",
            description="Programa especial para estudiantes de medicina y carreras afines con compromiso de servicio en zonas rurales.",
            type="nacional",
            level="grado",
            areas=["medicina", "enfermería", "salud pública", "odontología"],
            keywords=["medicina", "salud", "grado", "servicios rurales"],
            min_average=84.0,
            min_document_score=65.0,
            min_english=None,
            max_age=24,
            first_gen_preferred=True,
            disability_friendly=True,
            max_salary_dop=70000.0,
            coverage="completa",
            regions_preferred=["Cibao Nordeste", "Enriquillo", "Yuma"],
            status="abierta",
            deadline="05 de junio de 2026",
            open_since="20 de marzo de 2026",
            slots=40,
            modality="presencial",
            priorities=["equidad", "servicio rural", "salud pública"],
        ),
        ScholarshipOffer(
            id="maestria-educacion-nacional-2026",
            title="Maestría Educación mención Pedagogía y Liderazgo",
            provider="Ministerio de Educación",
            description="Formación de maestros y formadores educativos para fortalecer la calidad de la enseñanza en el país.",
            type="nacional",
            level="maestria",
            areas=["educación", "pedagogía", "liderazgo educativo"],
            keywords=["maestría", "educación", "pedagogía", "docencia"],
            min_average=82.0,
            min_document_score=68.0,
            min_english=None,
            max_age=55,
            first_gen_preferred=True,
            disability_friendly=True,
            max_salary_dop=120000.0,
            coverage="parcial",
            regions_preferred=None,
            status="abierta",
            deadline="31 de mayo de 2026",
            open_since="18 de marzo de 2026",
            slots=60,
            modality="mixta",
            priorities=["educación", "equidad", "transformación docente"],
        ),
        ScholarshipOffer(
            id="maestria-produccion-agricola-nacional-2026",
            title="Maestría Producción Sostenible y Agroinnovación",
            provider="Ministerio de Agricultura",
            description="Formación avanzada en técnicas modernas de producción agrícola y ganadería sostenible.",
            type="nacional",
            level="maestria",
            areas=["agricultura", "agroinnovación", "sostenibilidad"],
            keywords=["maestría", "agricultura", "sostenible", "agroinnovación"],
            min_average=80.0,
            min_document_score=60.0,
            min_english=None,
            max_age=50,
            first_gen_preferred=True,
            disability_friendly=True,
            max_salary_dop=90000.0,
            coverage="matrícula",
            regions_preferred=["Cibao Sur", "Valdesia", "El Valle", "Enriquillo"],
            status="abierta",
            deadline="28 de mayo de 2026",
            open_since="15 de marzo de 2026",
            slots=35,
            modality="mixta",
            priorities=["desarrollo rural", "sostenibilidad", "productividad"],
        ),
        ScholarshipOffer(
            id="doctorado-salud-publica-internacional-2026",
            title="Doctorado Salud Pública y Políticas Sanitarias",
            provider="Organización Panamericana de la Salud",
            description="Doctorados para investigadores en salud pública con foco en políticas sanitarias y equidad.",
            type="internacional",
            level="doctorado",
            areas=["salud pública", "epidemiología", "políticas sanitarias"],
            keywords=["doctorado", "salud", "políticas", "epidemiología"],
            min_average=87.0,
            min_document_score=78.0,
            min_english=80.0,
            max_age=50,
            first_gen_preferred=False,
            disability_friendly=True,
            max_salary_dop=None,
            coverage="completa",
            regions_preferred=None,
            status="próxima_a_cerrar",
            deadline="20 de junio de 2026",
            open_since="01 de marzo de 2026",
            slots=5,
            modality="presencial",
            country_destination="América Latina",
            priorities=["salud pública", "investigación", "equidad"],
        ),
        ScholarshipOffer(
            id="maestria-finanzas-internacional-2026",
            title="MBA Finanzas e Inversión Internacional",
            provider="Consorcio de Escuelas de Negocios",
            description="Programa MBA con especialización en finanzas corporativas y mercados internacionales.",
            type="internacional",
            level="maestria",
            areas=["finanzas", "administración empresarial", "inversión"],
            keywords=["mba", "finanzas", "internacional", "negocios"],
            min_average=85.0,
            min_document_score=72.0,
            min_english=76.0,
            max_age=40,
            first_gen_preferred=False,
            disability_friendly=True,
            max_salary_dop=None,
            coverage="parcial",
            regions_preferred=None,
            status="abierta",
            deadline="30 de junio de 2026",
            open_since="10 de marzo de 2026",
            slots=12,
            modality="mixta",
            country_destination="Multipaís",
            priorities=["liderazgo empresarial", "innovación financiera"],
        ),
    ]


def calculate_compatibility_score(
    applicant_profile: Dict[str, Any],
    scholarship: ScholarshipOffer,
    prediction_probability: Optional[float] = None,
) -> float:
    """
    Calcula un score de compatibilidad (0-1) entre el perfil del postulante y la beca.
    
    Considera: edad, promedio, índice documental, idioma (si aplica), 
    beneficios especiales, e idealmente la probabilidad predicha por el modelo.
    """
    score = 0.5  # Base neutra
    
    # Validaciones duras (disqualifiers)
    try:
        edad = int(applicant_profile.get("edad") or 0)
        if edad < scholarship.min_age or edad > scholarship.max_age:
            return 0.0
    except (ValueError, TypeError):
        pass
    
    try:
        tipo_beca = applicant_profile.get("tipo_beca", "").lower()
        if tipo_beca and tipo_beca != scholarship.type:
            return 0.1  # Penalización fuerte pero no eliminación total
    except Exception:
        pass
    
    # Promedio académico (peso: 25%)
    try:
        promedio = float(applicant_profile.get("promedio_academico") or 0)
        if promedio >= scholarship.min_average:
            score += 0.20
        elif promedio >= scholarship.min_average - 5:
            score += 0.10
    except (ValueError, TypeError):
        pass
    
    # Score documental (peso: 20%)
    try:
        score_doc = float(applicant_profile.get("score_documental") or 0)
        if score_doc >= scholarship.min_document_score:
            score += 0.15
        elif score_doc >= scholarship.min_document_score - 10:
            score += 0.08
    except (ValueError, TypeError):
        pass
    
    # Inglés si es internacional (peso: 15%)
    if scholarship.type == "internacional" and scholarship.min_english is not None:
        try:
            ingles = float(applicant_profile.get("puntaje_ingles") or 0)
            if ingles >= scholarship.min_english:
                score += 0.12
            elif ingles >= scholarship.min_english - 5:
                score += 0.06
        except (ValueError, TypeError):
            pass
    
    # Factores especiales (peso: 15%)
    if scholarship.first_gen_preferred and applicant_profile.get("primera_generacion_universitaria") == 1:
        score += 0.10
    
    if scholarship.disability_friendly and applicant_profile.get("discapacidad") == 1:
        score += 0.05
    
    # Restricción de salario (peso: 10%)
    if scholarship.max_salary_dop is not None:
        try:
            per_capita_income = float(applicant_profile.get("ingreso_hogar_mensual_dop") or 0) / max(
                int(applicant_profile.get("miembros_hogar") or 1), 1
            )
            if per_capita_income <= scholarship.max_salary_dop:
                score += 0.08
        except (ValueError, TypeError):
            pass
    
    # Región (peso: 5%)
    if scholarship.regions_preferred:
        region = applicant_profile.get("region", "").strip()
        if region in scholarship.regions_preferred:
            score += 0.05
    
    # Aplicar probabilidad del modelo si está disponible (ajuste final)
    if prediction_probability is not None and prediction_probability > 0:
        score = score * 0.7 + prediction_probability * 0.3
    
    return min(1.0, max(0.0, score))


def rank_scholarships_for_applicant(
    applicant_profile: Dict[str, Any],
    scholarships: List[ScholarshipOffer],
    prediction_probability: Optional[float] = None,
    top_n: int = 3,
) -> List[tuple[ScholarshipOffer, float]]:
    """
    Rankea un listado de becas por compatibilidad con el perfil del postulante.
    
    Retorna una lista de tuplas (scholarship, score) ordenadas por score descendente.
    """
    scores = []
    for scholarship in scholarships:
        if scholarship.status == "cerrada":
            continue
        
        score = calculate_compatibility_score(
            applicant_profile,
            scholarship,
            prediction_probability=prediction_probability,
        )
        scores.append((scholarship, score))
    
    # Ordenar por score descendente
    ranked = sorted(scores, key=lambda x: x[1], reverse=True)
    
    return ranked[:top_n] if top_n > 0 else ranked

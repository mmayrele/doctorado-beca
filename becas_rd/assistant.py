from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from .portal import get_portal_scholarships, get_scholarship_by_id
from .scholarships_offerings import (
    ScholarshipOffer,
    calculate_compatibility_score,
    generate_demo_scholarships_catalog,
    rank_scholarships_for_applicant,
)


@dataclass
class RetrievalChunk:
    source: str
    text: str
    score: float
    kind: str = "doc"
    label: str = ""
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ScholarshipRecommendation:
    scholarship_id: str
    title: str
    score: float
    fit_label: str
    reasons: List[str]
    gaps: List[str]
    next_step: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "scholarship_id": self.scholarship_id,
            "title": self.title,
            "score": round(self.score, 2),
            "fit_label": self.fit_label,
            "reasons": self.reasons,
            "gaps": self.gaps,
            "next_step": self.next_step,
        }


@dataclass
class AssistantAnswer:
    answer: str
    intent: str
    references: List[RetrievalChunk]
    recommendations: List[ScholarshipRecommendation]
    suggestions: List[str]
    provider: str

    def to_dict(self) -> Dict[str, Any]:
        return {
            "answer": self.answer,
            "intent": self.intent,
            "references": [
                {
                    "source": item.source,
                    "label": item.label,
                    "kind": item.kind,
                    "score": round(item.score, 4),
                }
                for item in self.references
            ],
            "recommendations": [item.to_dict() for item in self.recommendations],
            "suggestions": self.suggestions,
            "provider": self.provider,
        }


class ScholarshipAssistant:
    """Asistente de orientacion para becas con grounding local y generacion LLM."""

    def __init__(
        self,
        docs_paths: Sequence[str | Path],
        scholarships: Sequence[Dict[str, Any]] | None = None,
        use_demo_scholarships: bool = True,
        llm_client: Any | None = None,
        model: str | None = None,
    ):
        self.docs_paths = [Path(p) for p in docs_paths]
        self.scholarships = list(scholarships or get_portal_scholarships())
        self.use_demo_scholarships = use_demo_scholarships
        self.demo_scholarships: List[ScholarshipOffer] = (
            generate_demo_scholarships_catalog() if use_demo_scholarships else []
        )
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
        self.llm_client = llm_client if llm_client is not None else self._build_llm_client()
        self.chunks: List[RetrievalChunk] = []
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            min_df=1,
            stop_words=None,
            lowercase=True,
            strip_accents="unicode",
            sublinear_tf=True,
        )
        self._fit_index()

    def _build_llm_client(self) -> Any | None:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return None
        try:
            from openai import OpenAI
        except Exception:
            return None
        return OpenAI(api_key=api_key)

    def _read_chunks(self) -> List[RetrievalChunk]:
        items: List[RetrievalChunk] = []

        for path in self.docs_paths:
            if not path.exists():
                continue
            text = path.read_text(encoding="utf-8")
            items.extend(self._chunk_markdown(path.name, text))

        for scholarship in self.scholarships:
            scholarship_text = " ".join(
                [
                    scholarship["title"],
                    scholarship["description"],
                    f"Tipo: {scholarship['type']}. Nivel: {scholarship['level']}.",
                    f"Areas: {', '.join(scholarship.get('areas', []))}.",
                    f"Prioridades: {', '.join(scholarship.get('priorities', []))}.",
                    f"Requisitos: {' '.join(scholarship.get('requirements', []))}.",
                    f"Documentos: {' '.join(scholarship.get('documents', []))}.",
                ]
            )
            items.append(
                RetrievalChunk(
                    source="catalogo_becas_portal",
                    label=scholarship["title"],
                    text=scholarship_text,
                    score=0.0,
                    kind="scholarship",
                    metadata={"scholarship_id": scholarship["id"]},
                )
            )

        return items

    def _chunk_markdown(self, source: str, text: str) -> List[RetrievalChunk]:
        chunks: List[RetrievalChunk] = []
        current_section = "General"
        buffer: List[str] = []

        def flush() -> None:
            nonlocal buffer
            if not buffer:
                return
            block = " ".join(part.strip() for part in buffer if part.strip())
            if len(block) < 35:
                buffer = []
                return
            chunks.append(
                RetrievalChunk(
                    source=source,
                    label=current_section,
                    text=block,
                    score=0.0,
                    kind="doc",
                    metadata={"section": current_section},
                )
            )
            buffer = []

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                flush()
                continue
            if line.startswith("#"):
                flush()
                current_section = re.sub(r"^#+\s*", "", line).strip() or current_section
                continue
            buffer.append(line)

        flush()
        return chunks

    def _fit_index(self) -> None:
        self.chunks = self._read_chunks()
        if not self.chunks:
            self._matrix = None
            return
        corpus = [chunk.text for chunk in self.chunks]
        self._matrix = self.vectorizer.fit_transform(corpus)

    def retrieve(
        self,
        question: str,
        top_k: int = 4,
        min_score: float = 0.05,
        kinds: Sequence[str] | None = None,
    ) -> List[RetrievalChunk]:
        if self._matrix is None or not self.chunks:
            return []
        q_vec = self.vectorizer.transform([question])
        scores = (self._matrix @ q_vec.T).toarray().ravel()
        if not np.any(scores):
            return []
        order = np.argsort(scores)[::-1]
        out: List[RetrievalChunk] = []
        allowed = set(kinds or [])

        for idx in order:
            score = float(scores[idx])
            if score < min_score:
                continue
            chunk = self.chunks[idx]
            if allowed and chunk.kind not in allowed:
                continue
            out.append(
                RetrievalChunk(
                    source=chunk.source,
                    label=chunk.label,
                    text=chunk.text,
                    score=score,
                    kind=chunk.kind,
                    metadata=chunk.metadata,
                )
            )
            if len(out) >= top_k:
                break
        return out

    def detect_intent(self, question: str, selected_convocation_id: str | None = None) -> str:
        q = _normalize_text(question)

        if any(word in q for word in ["recomienda", "recomiendas", "cual beca", "que beca", "encaja", "encajan"]):
            return "recommendation"
        if any(word in q for word in ["documento", "documentos", "requisito", "requisitos", "papeles"]):
            return "documents"
        if any(word in q for word in ["paso", "pasos", "proceso", "postular", "aplicar"]):
            return "process"
        if any(word in q for word in ["elegible", "elegibilidad", "probabilidad", "califico", "califica"]):
            return "eligibility"
        if selected_convocation_id or any(word in q for word in ["convocatoria", "beca", "maestria", "doctorado"]):
            return "catalog"
        return "general"

    def recommend_scholarships(
        self,
        question: str,
        applicant_context: Dict[str, Any] | None = None,
        prediction: Dict[str, Any] | None = None,
        selected_convocation_id: str | None = None,
        top_k: int = 5,
    ) -> List[ScholarshipRecommendation]:
        """
        Recomienda becas usando:
        1. Sistema de ranking inteligente (ScholarshipOffer) si hay perfil y becas demo disponibles
        2. Filtrado por palabras clave DEL PERFIL + LA PREGUNTA del usuario
        3. Retorna lista vacía si se especifica un área y no hay coincidencias
        """
        profile = applicant_context or {}
        prediction_prob = _to_float((prediction or {}).get("probability"))
        recommendations: List[ScholarshipRecommendation] = []

        if self.use_demo_scholarships and self.demo_scholarships:
            carrera_interes = str(profile.get("programa_interes") or profile.get("tipo_beca") or "").lower().strip()
            interest_terms = _extract_interest_terms(question, applicant_context)

            generic_words = {"dame", "becas", "quiero", "cual", "cuales", "which", "what", "esto", "eso", "que", "para", "sobre", "busco", "tengo"}
            domain_interest_terms = [t for t in interest_terms if t.lower() not in generic_words and len(t) > 4]

            relevant_scholarships = []
            seen_ids = set()

            # Paso 1: Si el usuario especificó programa_interes, filtro SOLO esas becas
            if carrera_interes:
                for scholarship in self.demo_scholarships:
                    if scholarship.id in seen_ids:
                        continue
                    combined_text = " ".join(
                        scholarship.areas + scholarship.keywords + [scholarship.title.lower()]
                    ).lower()
                    profile_words = [w.strip() for w in carrera_interes.lower().split() if len(w.strip()) > 2]
                    if any(word in combined_text for word in profile_words):
                        relevant_scholarships.append(scholarship)
                        seen_ids.add(scholarship.id)

            # Paso 2: Si NO hay becas por programa_interes, filtrar por términos de la pregunta
            if not relevant_scholarships and domain_interest_terms:
                # Buscar términos ESPECÍFICOS de dominio (informática, salud, ingeniería, etc.)
                domain_keywords = {"informática", "ingeniería", "salud", "medicina", "datos",
                                 "tecnología", "IA", "software", "desarrollo", "educación",
                                 "derecho", "administración", "humanidades", "ciencia",
                                 "maestría", "doctorado", "grado"}
                
                # Filtrar para obtener SOLO keywords de dominio
                specific_terms = [t for t in domain_interest_terms 
                                 if t.lower() in domain_keywords]
                
                # Si hay términos específicos, buscar PRIMERO en áreas (más específico)
                if specific_terms:
                    for scholarship in self.demo_scholarships:
                        if scholarship.id in seen_ids:
                            continue
                        
                        # PRIMERO: buscar en áreas
                        areas_lower = [a.lower() for a in scholarship.areas]
                        for term in specific_terms:
                            if term.lower() in areas_lower:
                                relevant_scholarships.append(scholarship)
                                seen_ids.add(scholarship.id)
                                break
                    
                    # SEGUNDO: si no hay matches por área, buscar en keywords
                    if not relevant_scholarships:
                        for scholarship in self.demo_scholarships:
                            if scholarship.id in seen_ids:
                                continue
                            keyword_text = " ".join(scholarship.keywords).lower()
                            for term in specific_terms:
                                if term.lower() in keyword_text:
                                    relevant_scholarships.append(scholarship)
                                    seen_ids.add(scholarship.id)
                                    break

            # Paso 3: Si aún no hay coincidencias, usar todo el catálogo
            if not relevant_scholarships:
                relevant_scholarships = list(self.demo_scholarships)

            # Filtro por tipo_beca y nivel_estudio si el usuario los especificó
            requested_type = str(profile.get("tipo_beca") or "").lower().strip()
            requested_level = str(profile.get("nivel_estudio") or "").lower().strip()
            
            if requested_type or requested_level:
                # Mapear nombres a lo que espera el sistema
                level_mapping = {
                    "grado": "grado",
                    "maestria": "maestria",
                    "maestría": "maestria",
                    "doctorado": "doctorado",
                }
                
                filtered_by_criteria = []
                for scholarship in relevant_scholarships:
                    match = True
                    
                    # Filtrar por tipo si se especificó
                    if requested_type and scholarship.type != requested_type:
                        match = False
                    
                    # Filtrar por nivel si se especificó
                    if requested_level:
                        scholarship_level = scholarship.level.lower() if scholarship.level else ""
                        requested_level_mapped = level_mapping.get(requested_level, requested_level)
                        if scholarship_level != requested_level_mapped:
                            match = False
                    
                    if match:
                        filtered_by_criteria.append(scholarship)
                
                # Si hay coincidencias con los criterios, usar esas; si no, mantener las relevantes
                if filtered_by_criteria:
                    relevant_scholarships = filtered_by_criteria

            # Rankear las becas relevantes
            if relevant_scholarships:
                try:
                    ranked_items = rank_scholarships_for_applicant(
                        applicant_profile=profile,
                        scholarships=relevant_scholarships,
                        prediction_probability=prediction_prob,
                        top_n=top_k * 3,
                    )

                    for scholarship_offer, compat_score in ranked_items:
                        # FIX: era `<= 0.0` — descartaba scores exactamente 0 que son válidos
                        if compat_score < 0.0:
                            continue

                        reasons = self._build_reasons_from_offer(profile, scholarship_offer, compat_score)
                        gaps = self._build_gaps_from_offer(profile, scholarship_offer)
                        fit_label = _fit_label_for_score(compat_score * 100, gaps)
                        next_step = _next_step_for_recommendation(
                            fit_label,
                            scholarship_offer.to_dict(),
                            gaps,
                        )

                        recommendations.append(
                            ScholarshipRecommendation(
                                scholarship_id=scholarship_offer.id,
                                title=scholarship_offer.title,
                                score=compat_score * 100,
                                fit_label=fit_label,
                                reasons=reasons[:3]
                                or ["Tiene cierta afinidad basada en tu perfil academico y socioeconomico."],
                                gaps=gaps[:3],
                                next_step=next_step,
                            )
                        )

                        if len(recommendations) >= top_k:
                            break
                except Exception:
                    pass

                # Fallback si el ranking no produjo resultados
                if not recommendations:
                    # Estrategia 1: buscar por área si el usuario especificó una
                    if carrera_interes:
                        area_scholarships = []
                        for scholarship in self.demo_scholarships:
                            combined_text = " ".join(
                                scholarship.areas + scholarship.keywords + [scholarship.title.lower()]
                            ).lower()
                            profile_words = [w.strip() for w in carrera_interes.lower().split() if len(w.strip()) > 2]
                            if any(word in combined_text for word in profile_words):
                                area_scholarships.append(scholarship)

                        if area_scholarships:
                            scored_scholarships = []
                            for scholarship in area_scholarships:
                                compat_score = calculate_compatibility_score(profile, scholarship)
                                scored_scholarships.append((scholarship, compat_score))
                            scored_scholarships.sort(key=lambda x: x[1], reverse=True)

                            area_keywords = [w.strip() for w in carrera_interes.split() if len(w.strip()) > 2]
                            area_name = area_keywords[0].capitalize() if area_keywords else "tu área"

                            for scholarship, compat_score in scored_scholarships[:top_k]:
                                reasons = self._build_reasons_from_offer(profile, scholarship, compat_score)
                                gaps = self._build_gaps_from_offer(profile, scholarship)

                                if gaps and compat_score <= 0.0:
                                    reasons.insert(0, f"Aunque tu perfil no coincide perfectamente (limitaciones: {'; '.join(gaps[:2])}), esta es la opción más cercana en {area_name}.")
                                elif gaps:
                                    reasons.insert(0, f"Aunque hay algunas diferencias con tu perfil, esta es una buena opción en {area_name}.")
                                else:
                                    reasons.insert(0, f"Esta es la mejor opción disponible en {area_name} según tu perfil.")

                                recommendations.append(
                                    ScholarshipRecommendation(
                                        scholarship_id=scholarship.id,
                                        title=scholarship.title,
                                        score=max(50.0, compat_score * 100),
                                        fit_label="Opción disponible en tu área",
                                        reasons=reasons[:3],
                                        gaps=gaps[:2],
                                        next_step="Revisa esta beca aunque no sea perfecta - podría ser una buena oportunidad.",
                                    )
                                )
                                if len(recommendations) >= top_k:
                                    break

                    # Estrategia 2: compatibilidad general sobre las becas relevantes
                    # FIX: era `> 0.0` — ahora incluye scores exactamente 0
                    if not recommendations:
                        scored = []
                        for scholarship in relevant_scholarships:
                            compat_score = calculate_compatibility_score(profile, scholarship)
                            scored.append((scholarship, compat_score))
                        scored.sort(key=lambda x: x[1], reverse=True)

                        for scholarship, compat_score in scored[:top_k]:
                            reasons = self._build_reasons_from_offer(profile, scholarship, compat_score)
                            recommendations.append(
                                ScholarshipRecommendation(
                                    scholarship_id=scholarship.id,
                                    title=scholarship.title,
                                    score=max(30.0, compat_score * 100),
                                    fit_label="Opción disponible",
                                    reasons=reasons or ["Opción disponible en el catálogo."],
                                    gaps=[],
                                    next_step="Explora esta beca para más información.",
                                )
                            )
                            if len(recommendations) >= top_k:
                                break

        # FIX PRINCIPAL: Fallback final simplificado.
        # Antes la condición era tan restrictiva que se bloqueaba cuando había
        # domain_interest_terms, causando que el asistente siempre dijera "no hay oferta".
        # Ahora se activa siempre que no haya recomendaciones.
        if not recommendations and self.demo_scholarships:
            for scholarship in self.demo_scholarships[:top_k]:
                recommendations.append(
                    ScholarshipRecommendation(
                        scholarship_id=scholarship.id,
                        title=scholarship.title,
                        score=50.0,
                        fit_label="Opción disponible",
                        reasons=["Opción disponible en el catálogo de becas."],
                        gaps=["Proporciona más datos de tu perfil para recomendaciones personalizadas."],
                        next_step="Cuéntame tu área de interés, nivel de estudio y tipo de beca que buscas.",
                    )
                )

        return recommendations[:top_k]

    def _build_reasons_from_offer(
        self, profile: Dict[str, Any], offer: ScholarshipOffer, compat_score: float
    ) -> List[str]:
        """Genera razones explícitas del matching con ScholarshipOffer."""
        reasons: List[str] = []

        programa_interes = str(profile.get("programa_interes") or "").lower()
        if programa_interes and any(area.lower() in programa_interes for area in offer.areas):
            reasons.append(f"¡Excelente! Esta beca es específica para {offer.areas[0]} que es tu área de interés.")
        elif programa_interes:
            reasons.append(f"Aunque tu programa es {programa_interes}, esta beca en {offer.areas[0]} puede abrirte nuevas oportunidades.")

        try:
            edad = int(profile.get("edad") or 0)
            if offer.min_age <= edad <= offer.max_age:
                reasons.append(f"Tu edad ({edad}) cumple con el rango objetivo de la beca.")
        except (ValueError, TypeError):
            pass

        try:
            promedio = float(profile.get("promedio_academico") or 0)
            if promedio >= offer.min_average:
                reasons.append(
                    f"Tu rendimiento académico ({promedio:.1f}) supera el mínimo requerido ({offer.min_average:.1f})."
                )
        except (ValueError, TypeError):
            pass

        if offer.first_gen_preferred and profile.get("primera_generacion_universitaria") == 1:
            reasons.append("✓ Como primera generación universitaria, tienes prioridad en esta beca.")

        if offer.disability_friendly and profile.get("tiene_discapacidad") == 1:
            reasons.append("✓ Esta beca está habilitada para estudiantes con discapacidades.")

        if offer.type == "internacional":
            reasons.append(f"Oportunidad internacional: Estudiarías en {offer.country_destination}.")

        if offer.coverage == "completa":
            reasons.append("¡Cobertura completa! Incluye matrícula, alojamiento y manutención.")
        elif offer.coverage == "parcial":
            reasons.append("Cobertura parcial: Cubre matrícula y algunos gastos adicionales.")

        if compat_score >= 0.75:
            reasons.append("Tu perfil es altamente compatible con esta oferta.")
        elif compat_score >= 0.55:
            reasons.append("Tu perfil tiene buena compatibilidad con esta beca.")

        return reasons

    def _build_gaps_from_offer(self, profile: Dict[str, Any], offer: ScholarshipOffer) -> List[str]:
        """Genera gaps/mejoras necesarias según ScholarshipOffer."""
        gaps: List[str] = []

        try:            
            promedio = 90.50 #float(profile.get("promedio_academico") or 0)
            if promedio < offer.min_average:
                gaps.append(
                    f"Necesitas elevar tu promedio a {offer.min_average:.1f} (actualmente {promedio:.1f})."
                )
        except (ValueError, TypeError):
            pass

        try:
            score_doc = float(profile.get("score_documental") or 0)
            if score_doc < offer.min_document_score:
                gaps.append(
                    f"Tu expediente documental necesita alcanzar {offer.min_document_score:.0f}% (actualmente {score_doc:.0f}%)."
                )
        except (ValueError, TypeError):
            pass

        if offer.type == "internacional" and offer.min_english is not None:
            try:
                ingles = float(profile.get("puntaje_ingles") or 0)
                if ingles < offer.min_english:
                    gaps.append(f"Necesitas mejorar tu ingles hacia {offer.min_english:.0f} (tienes {ingles:.0f}).")
            except (ValueError, TypeError):
                gaps.append(f"Esta beca internacional requiere ingles en nivel {offer.min_english}, necesitas validarlo.")

        if offer.max_salary_dop is not None:
            try:
                salary = float(profile.get("ingreso_hogar_mensual_dop") or 0)
                household = int(profile.get("miembros_hogar") or 1)
                if salary / household > offer.max_salary_dop:
                    gaps.append("El nivel de ingresos del hogar podria no cumplir con los requisitos de esta beca.")
            except (ValueError, TypeError):
                pass

        return gaps

    def answer(
        self,
        question: str,
        applicant_context: Dict[str, Any] | None = None,
        prediction: Dict[str, Any] | None = None,
        history: Sequence[Dict[str, Any]] | None = None,
        step_context: Dict[str, Any] | None = None,
        selected_convocation_id: str | None = None,
    ) -> AssistantAnswer:
        intent = self.detect_intent(question, selected_convocation_id=selected_convocation_id)
        recommendations = self.recommend_scholarships(
            question=question,
            applicant_context=applicant_context,
            prediction=prediction,
            selected_convocation_id=selected_convocation_id,
            top_k=3,
        )
        retrieval_query = self._build_retrieval_query(question, applicant_context, recommendations, selected_convocation_id)
        references = self.retrieve(retrieval_query, top_k=4, min_score=0.04)
        suggestions = self.build_suggestions(intent, applicant_context, recommendations, bool(prediction))

        provider = "local_fallback"
        answer = self._build_fallback_answer(
            question=question,
            intent=intent,
            applicant_context=applicant_context,
            prediction=prediction,
            recommendations=recommendations,
            references=references,
            selected_convocation_id=selected_convocation_id,
        )

        if self.llm_client is not None:
            try:
                answer = self._generate_with_llm(
                    question=question,
                    applicant_context=applicant_context,
                    prediction=prediction,
                    history=history,
                    step_context=step_context,
                    recommendations=recommendations,
                    references=references,
                    selected_convocation_id=selected_convocation_id,
                )
                provider = "openai"
            except Exception as e:
                print(f"ERROR OpenAI: {type(e).__name__}: {str(e)}")
                provider = "local_fallback"

        return AssistantAnswer(
            answer=answer,
            intent=intent,
            references=references[:3],
            recommendations=recommendations[:3],
            suggestions=suggestions,
            provider=provider,
        )

    def respond(
        self,
        question: str,
        applicant_context: Dict[str, Any] | None = None,
        prediction: Dict[str, Any] | None = None,
        history: Sequence[Dict[str, Any]] | None = None,
        step_context: Dict[str, Any] | None = None,
        selected_convocation_id: str | None = None,
    ) -> str:
        return self.answer(
            question=question,
            applicant_context=applicant_context,
            prediction=prediction,
            history=history,
            step_context=step_context,
            selected_convocation_id=selected_convocation_id,
        ).answer

    def build_suggestions(
        self,
        intent: str,
        applicant_context: Dict[str, Any] | None,
        recommendations: Sequence[ScholarshipRecommendation],
        has_prediction: bool,
    ) -> List[str]:
        tipo_beca = (applicant_context or {}).get("tipo_beca")
        suggestions = [
            "Que documentos me faltan para la beca que mejor encaja conmigo?",
            "Que becas del portal encajan con mi perfil?",
            "Explicame el proceso paso a paso.",
        ]

        if intent in {"recommendation", "catalog"}:
            suggestions.insert(0, "Comparame las dos becas que mejor encajan conmigo.")
        if tipo_beca == "internacional":
            suggestions.insert(0, "Que necesito reforzar para una beca internacional?")
        if has_prediction:
            suggestions.insert(0, "Interpretame mi resultado y dime cual beca deberia priorizar.")
        if recommendations:
            suggestions.insert(0, f"Que tan preparada estoy para {recommendations[0].title}?")

        deduped: List[str] = []
        for item in suggestions:
            if item not in deduped:
                deduped.append(item)
        return deduped[:5]

    def _build_retrieval_query(
        self,
        question: str,
        applicant_context: Dict[str, Any] | None,
        recommendations: Sequence[ScholarshipRecommendation],
        selected_convocation_id: str | None,
    ) -> str:
        profile = applicant_context or {}
        selected = get_scholarship_by_id(selected_convocation_id)
        parts = [question]

        if profile.get("tipo_beca"):
            parts.append(str(profile["tipo_beca"]))
        if profile.get("nivel_estudio"):
            parts.append(str(profile["nivel_estudio"]))
        if profile.get("programa_interes"):
            parts.append(str(profile["programa_interes"]))
        if selected:
            parts.append(selected["title"])
        elif recommendations:
            parts.append(recommendations[0].title)

        return " ".join(parts)

    def _generate_with_llm(
        self,
        question: str,
        applicant_context: Dict[str, Any] | None,
        prediction: Dict[str, Any] | None,
        history: Sequence[Dict[str, Any]] | None,
        step_context: Dict[str, Any] | None,
        recommendations: Sequence[ScholarshipRecommendation],
        references: Sequence[RetrievalChunk],
        selected_convocation_id: str | None,
    ) -> str:
        selected = get_scholarship_by_id(selected_convocation_id)

        rec_titles = ", ".join(r.title for r in recommendations[:3]) if recommendations else "NINGUNA - NO HAY BECAS DISPONIBLES"
        has_recommendations = bool(recommendations)

        prompt_parts = [
            "Consulta actual:",
            question,
            "",
            "Perfil del ciudadano:",
            _summarize_profile(applicant_context),
            "",
            "Resultado orientativo:",
            _summarize_prediction(prediction),
            "",
            "Paso actual del flujo:",
            _summarize_step_context(step_context),
            "",
            "Convocatoria seleccionada actualmente:",
            selected["title"] if selected else "No hay convocatoria seleccionada.",
            "",
            "Becas candidatas del portal (SOLO ESTAS):",
            _summarize_recommendations(recommendations) if has_recommendations else "NO HAY BECAS DISPONIBLES EN ESA AREA DE INTERES.",
            "",
            "Evidencia documental disponible:",
            _summarize_references(references),
            "",
            "Instrucciones de salida:",
            (
                "Responde en espanol, con tono mixto: claro, profesional y ligeramente empatico. "
                + ("SI NO HAY BECAS DISPONIBLES. Por favor responde: 'Lo lamento, no tenemos becas disponibles en ese area de interes en este momento. Intentaria buscando en areas relacionadas o me dices qué otras areas te interesan y veo qué opciones hay.'" if not has_recommendations else "")
                + ("NO INVENTES becas. Solo menciona estas: " + rec_titles + ". " if has_recommendations else "")
                + "No inventes requisitos fuera de la informacion provista. "
                + ("Si hay recomendaciones, menciona maximo 3 y explica por que encajan. " if has_recommendations else "")
                + "Cierra con un siguiente paso concreto."
            ),
        ]

        messages: List[Dict[str, Any]] = []

        if has_recommendations:
            system_content = (
                "Eres un orientador de becas del portal Beca tu Futuro. "
                "RESTRICCION CRITICA: Solo debes recomendar becas del portal provistas en el contexto. "
                f"Las UNICAS becas validas son: {rec_titles}. "
                "NO INVENTES becas de otras areas. "
                "No prometas adjudicacion oficial. No inventes requisitos ni fechas. "
                "Si el usuario pregunta sobre becas que no estan disponibles, dirigelo a las opciones recomendadas."
            )
        else:
            system_content = (
                "Eres un orientador de becas del portal Beca tu Futuro. "
                "RESTRICCION CRITICA: NO HAY BECAS DISPONIBLES en el area de interes del usuario. "
                "Debes responder que lamentablemente no hay becas disponibles en esa area y sugerir que busque en areas relacionadas. "
                "No inventes becas. No prometas adjudicacion oficial. No inventes requisitos ni fechas."
            )

        messages.append({
            "role": "system",
            "content": system_content
        })

        for item in (history or [])[-6:]:
            role = str(item.get("role") or "").strip()
            content = str(item.get("body") or item.get("content") or "").strip()
            if role in {"user", "assistant"} and content:
                messages.append({"role": role, "content": content[:2000]})

        messages.append({"role": "user", "content": "\n".join(prompt_parts)})

        response = self.llm_client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_completion_tokens=1024,
            timeout=10,
        )

        answer = ""
        if response.choices and len(response.choices) > 0:
            answer = response.choices[0].message.content or ""

        if not answer or not answer.strip():
            raise ValueError("El proveedor LLM no devolvio texto util.")
        return answer.strip()

    def _extract_output_text(self, response: Any) -> str:
        output_items = getattr(response, "output", None) or []
        texts: List[str] = []
        for item in output_items:
            content_items = getattr(item, "content", None) or []
            for content in content_items:
                text = getattr(content, "text", None)
                if text:
                    texts.append(str(text))
        return "\n".join(texts).strip()

    def _build_fallback_answer(
        self,
        question: str,
        intent: str,
        applicant_context: Dict[str, Any] | None,
        prediction: Dict[str, Any] | None,
        recommendations: Sequence[ScholarshipRecommendation],
        references: Sequence[RetrievalChunk],
        selected_convocation_id: str | None,
    ) -> str:
        selected = get_scholarship_by_id(selected_convocation_id)

        if intent in {"recommendation", "catalog"}:
            if recommendations:
                lead = recommendations[0]
                alternatives = ", ".join(item.title for item in recommendations[1:3])
                alt_text = f" Otras opciones viables son {alternatives}." if alternatives else ""
                gap_text = f" Lo que deberias reforzar primero: {lead.gaps[0]}" if lead.gaps else ""
                reason_sentence = " ".join(reason.rstrip(".") for reason in lead.reasons[:2]).strip()
                return (
                    f"Por lo que compartes, la beca del portal que mejor encaja ahora mismo es {lead.title}. "
                    f"Encaja porque {reason_sentence.lower()}"
                    + "."
                    + alt_text
                    + gap_text
                    + f" Siguiente paso recomendado: {lead.next_step}"
                )
            return (
                "Lo lamento, no tenemos becas disponibles en ese area de interes en este momento. "
                "Intentaria buscando en areas relacionadas o me dices qué otras areas te interesan y veo qué opciones hay."
            )

        if intent == "documents":
            if selected:
                docs = ", ".join(selected.get("documents", [])[:4])
                return (
                    f"Para {selected['title']} deberias priorizar estos documentos: {docs}. "
                    "Si quieres, tambien te digo cuales te faltan segun tu perfil actual."
                )
            if recommendations:
                lead = recommendations[0]
                return (
                    f"Para la beca que mejor te encaja ahora mismo, {lead.title}, "
                    f"deberias revisar primero: {lead.next_step}"
                )

        if intent == "eligibility" and prediction is not None:
            priority = prediction.get("priority_label", "media")
            explanation = prediction.get("explanation", "Tu perfil tiene una lectura orientativa disponible.")
            if recommendations:
                return (
                    f"Tu lectura orientativa actual es de prioridad {priority}. {explanation} "
                    f"Con ese panorama, yo priorizaria {recommendations[0].title}. {recommendations[0].next_step}"
                )
            return (
                f"Tu lectura orientativa actual es de prioridad {priority}. {explanation} "
                "Usa esta referencia para decidir si conviene aplicar ya o reforzar el perfil."
            )

        if intent == "process":
            reference_text = references[0].text if references else ""
            trimmed = _trim_sentence(reference_text, 220)
            return (
                "La ruta mas segura es: revisar convocatoria, confirmar requisitos, organizar documentos y luego pasar a la postulacion guiada. "
                + (trimmed + " " if trimmed else "")
                + "Si quieres, te lo convierto en un checklist segun tu perfil."
            )

        if references:
            snippet = _trim_sentence(references[0].text, 260)
            return (
                f"Esto es lo mas relevante que encontre para tu consulta: {snippet} "
                "Si quieres, lo reformulo como recomendacion de becas, requisitos o siguientes pasos."
            )

        return (
            "Puedo ayudarte mejor si me dices tu nivel de estudio, si buscas beca nacional o internacional "
            "y el area que quieres estudiar. Con eso te recomiendo opciones del portal y te digo por que encajan."
        )


def _default_docs() -> List[Path]:
    return [
        Path("docs/reglamento_becas_rd.md"),
        Path("docs/faq_becas_rd.md"),
    ]


def chat_assistant(
    question: str,
    applicant_context: Dict[str, Any] | None = None,
    assistant: ScholarshipAssistant | None = None,
    artifacts_path: str | Path = "artifacts/model_bundle.joblib",
) -> str:
    """Interfaz funcional para conversar con el asistente."""
    if assistant is None:
        assistant = ScholarshipAssistant(_default_docs())

    prediction = None
    if applicant_context is not None:
        try:
            from .modeling import predict_eligibility
            prediction = predict_eligibility(applicant=applicant_context, artifacts_path=artifacts_path)
        except Exception:
            prediction = None

    return assistant.respond(question=question, applicant_context=applicant_context, prediction=prediction)


def _normalize_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.lower()).strip()


def _trim_sentence(value: str, limit: int) -> str:
    if len(value) <= limit:
        return value
    return value[: limit - 1].rstrip() + "…"


def _to_float(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _extract_interest_terms(question: str, applicant_context: Dict[str, Any] | None) -> List[str]:
    profile = applicant_context or {}
    raw = " ".join(
        [
            question,
            str(profile.get("programa_interes") or ""),
            str(profile.get("objetivo_profesional") or ""),
            str(profile.get("universidad_destino") or ""),
        ]
    )
    tokens = re.findall(r"[a-záéíóúñ]{4,}", _normalize_text(raw))
    return list(dict.fromkeys(tokens))


def _fit_label_for_score(score: float, gaps: Sequence[str]) -> str:
    if score >= 58 and len(gaps) <= 1:
        return "alta afinidad"
    if score >= 34:
        return "afinidad media"
    return "todavia no recomendable"


def _next_step_for_recommendation(fit_label: str, scholarship: Dict[str, Any], gaps: Sequence[str]) -> str:
    if fit_label == "alta afinidad":
        return f"Abre la postulacion guiada de {scholarship['title']} y cierra documentos criticos."
    if gaps:
        return gaps[0]
    return f"Revisa requisitos y documentos de {scholarship['title']} antes de postular."


def _summarize_profile(applicant_context: Dict[str, Any] | None) -> str:
    profile = applicant_context or {}
    meaningful = {key: value for key, value in profile.items() if value not in (None, "", [])}
    if not meaningful:
        return "Aun no hay suficientes datos del ciudadano."
    parts = []
    ordered_fields = [
        "tipo_beca",
        "nivel_estudio",
        "programa_interes",
        "universidad_destino",
        "promedio_academico",
        "puntaje_ingles",
        "score_documental",
        "provincia",
    ]
    for field_name in ordered_fields:
        if field_name in meaningful:
            parts.append(f"{field_name}: {meaningful[field_name]}")
    return "; ".join(parts) if parts else "Perfil parcial disponible."


def _summarize_prediction(prediction: Dict[str, Any] | None) -> str:
    if not prediction:
        return "No hay resultado orientativo disponible."
    return (
        f"Prioridad {prediction.get('priority_label', 'media')}; "
        f"probabilidad {round(float(prediction.get('probability', 0.0)) * 100)}%; "
        f"{prediction.get('explanation', '')}"
    )


def _summarize_step_context(step_context: Dict[str, Any] | None) -> str:
    if not step_context:
        return "Sin contexto adicional del flujo."
    return (
        f"Modo {step_context.get('mode', 'quick')}; "
        f"paso {step_context.get('step_id', 'general')}; "
        f"titulo {step_context.get('step_title', 'sin titulo')}."
    )


def _summarize_recommendations(recommendations: Sequence[ScholarshipRecommendation]) -> str:
    if not recommendations:
        return "No hay recomendaciones de becas suficientemente fuertes."
    lines = []
    for item in recommendations[:3]:
        reason = item.reasons[0] if item.reasons else "Afinidad parcial."
        gap = item.gaps[0] if item.gaps else "Sin brechas criticas detectadas."
        lines.append(
            f"- {item.title} ({item.fit_label}, score {round(item.score, 1)}): {reason} Brecha principal: {gap}"
        )
    return "\n".join(lines)


def _summarize_references(references: Sequence[RetrievalChunk]) -> str:
    if not references:
        return "No se recupero evidencia documental fuerte."
    lines = []
    for item in references[:3]:
        label = item.label or item.source
        lines.append(f"- [{item.source} / {label}] {_trim_sentence(item.text, 220)}")
    return "\n".join(lines)
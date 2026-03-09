#!/usr/bin/env python3
"""
Script demo para probar el sistema de recomendación de becas con matching inteligente.
Muestra cómo las recomendaciones se rankean según el perfil del postulante.
"""

import sys
from pathlib import Path

# Agregar parent dir al path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from becas_rd.scholarships_offerings import (
    generate_demo_scholarships_catalog,
    rank_scholarships_for_applicant,
)

# Perfiles de ejemplo
PROFILE_1 = {
    "edad": 22,
    "genero": "femenino",
    "provincia": "Distrito Nacional",
    "region": "Ozama",
    "zona": "urbana",
    "tipo_beca": "nacional",
    "nivel_estudio": "grado",
    "ingreso_hogar_mensual_dop": 45000,
    "miembros_hogar": 4,
    "promedio_academico": 88,
    "score_documental": 72,
    "horas_voluntariado": 120,
    "puntaje_ingles": 65,
    "costo_anual_programa_dop": 120000,
    "primera_generacion_universitaria": 1,
    "discapacidad": 0,
}

PROFILE_2 = {
    "edad": 28,
    "genero": "masculino",
    "provincia": "Santiago",
    "region": "Cibao Norte",
    "zona": "urbana",
    "tipo_beca": "internacional",
    "nivel_estudio": "maestria",
    "ingreso_hogar_mensual_dop": 120000,
    "miembros_hogar": 3,
    "promedio_academico": 86,
    "score_documental": 80,
    "horas_voluntariado": 180,
    "puntaje_ingles": 78,
    "costo_anual_programa_dop": 250000,
    "primera_generacion_universitaria": 0,
    "discapacidad": 0,
}

PROFILE_3 = {
    "edad": 35,
    "genero": "femenino",
    "provincia": "San Cristobal",
    "region": "Valdesia",
    "zona": "rural",
    "tipo_beca": "nacional",
    "nivel_estudio": "maestria",
    "ingreso_hogar_mensual_dop": 60000,
    "miembros_hogar": 5,
    "promedio_academico": 84,
    "score_documental": 75,
    "horas_voluntariado": 200,
    "puntaje_ingles": 60,
    "costo_anual_programa_dop": 80000,
    "primera_generacion_universitaria": 1,
    "discapacidad": 0,
}


def main():
    """Ejecuta la demo de recomendaciones."""
    scholarships = generate_demo_scholarships_catalog()

    print("=" * 80)
    print("DEMO: Sistema de Recomendación de Becas con Matching Inteligente")
    print("=" * 80)
    print(f"\nTotal de becas disponibles en el catálogo demo: {len(scholarships)}\n")

    test_cases = [
        ("Perfil 1: Estudiante de Grado (Primera generación, zona urbana)", PROFILE_1, None),
        ("Perfil 2: Candidato a Maestría Internacional (Perfil técnico sólido)", PROFILE_2, 0.75),
        ("Perfil 3: Adulto para Maestría Nacional (Necesidad económica, zona rural)", PROFILE_3, 0.55),
    ]

    for title, profile, prediction_prob in test_cases:
        print("\n" + "=" * 80)
        print(title)
        print("=" * 80)

        # Mostrar datos del perfil
        print(f"\nDatos del Perfil:")
        print(f"  - Edad: {profile['edad']} años")
        print(f"  - Tipo de beca: {profile['tipo_beca']}")
        print(f"  - Nivel de estudio: {profile['nivel_estudio']}")
        print(f"  - Promedio académico: {profile['promedio_academico']}")
        print(f"  - Score documental: {profile['score_documental']}")
        print(f"  - Puntaje inglés: {profile['puntaje_ingles']}")
        print(f"  - Ingreso hogar mensual: DOP {profile['ingreso_hogar_mensual_dop']:,}")
        print(f"  - Primera generación universitaria: {'Sí' if profile['primera_generacion_universitaria'] else 'No'}")
        print(f"  - Región: {profile['region']}")
        print(f"  - Zona: {profile['zona']}")
        if prediction_prob:
            print(f"  - Probabilidad predicha por modelo ML: {prediction_prob*100:.0f}%")

        # Rankear becas
        ranked = rank_scholarships_for_applicant(
            applicant_profile=profile,
            scholarships=scholarships,
            prediction_probability=prediction_prob,
            top_n=5,
        )

        print(f"\n{'TOP 5 BECAS RECOMENDADAS':^80}")
        print("-" * 80)

        for idx, (scholarship, score) in enumerate(ranked, 1):
            score_pct = score * 100
            if score_pct >= 75:
                fit = "🟢 EXCELENTE FIT"
            elif score_pct >= 60:
                fit = "🟡 BUEN FIT"
            elif score_pct >= 45:
                fit = "🟠 FIT MODERADO"
            else:
                fit = "🔴 FIT BAJO"

            print(f"\n{idx}. {scholarship.title}")
            print(f"   Compatibilidad: {fit} ({score_pct:.1f}%)")
            print(f"   Provider: {scholarship.provider}")
            print(f"   Tipo: {scholarship.type.capitalize()} | Nivel: {scholarship.level.capitalize()}")
            print(f"   Req. Promedio Mín: {scholarship.min_average} | Req. Inglés: {scholarship.min_english or 'N/A'}")
            print(f"   Cobertura: {scholarship.coverage} | Deadline: {scholarship.deadline}")
            print(f"   Slots disponibles: {scholarship.slots}")

        print("\n" + "=" * 80)


if __name__ == "__main__":
    main()

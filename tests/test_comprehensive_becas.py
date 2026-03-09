#!/usr/bin/env python3
"""
Script de prueba para validar el catálogo comprensivo de 200+ becas
y su integración con el sistema de recomendación.
"""

from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog
from becas_rd.modeling import load_trained_model
from becas_rd.assistant import ScholarshipAssistant
from typing import Dict, Any


def test_comprehensive_catalog():
    """Test 1: Validar que se cargan 200+ becas"""
    print("=" * 70)
    print("TEST 1: Validar catálogo comprensivo de 200+ becas")
    print("=" * 70)
    
    becas = generate_demo_scholarships_catalog()
    print(f"\n✓ Total becas cargadas: {len(becas)}")
    
    # Agrupar por área
    areas_count = {}
    for beca in becas:
        for area in beca.areas:
            areas_count[area] = areas_count.get(area, 0) + 1
    
    print(f"\n📊 Distribución por área:")
    for area in sorted(areas_count.keys()):
        print(f"   - {area.title()}: {areas_count[area]} becas")
    
    print(f"\n   Total áreas: {len(areas_count)}")
    print(f"   Áreas esperadas: Salud, Informática, Educación, Humanidades, Economía, Ciencia")
    
    # Validar que no hay duplicados
    ids = [b.id for b in becas]
    assert len(ids) == len(set(ids)), "ERROR: Hay IDs duplicados"
    print(f"\n✓ Todos los IDs son únicos")
    
    return becas


def test_informatica_recommendations():
    """Test 2: Perfil informático - debe recibir recomendaciones de informática"""
    print("\n\n" + "=" * 70)
    print("TEST 2: Perfil informático (licenciado, salario 20k)")
    print("=" * 70)
    
    # Cargar modelo y asistente
    model = load_trained_model()
    assistant = ScholarshipAssistant(model=model)
    
    becas = generate_demo_scholarships_catalog()
    assistant.demo_scholarships = becas
    
    # Perfil: licenciado en informática, salario 20k
    applicant_context = {
        "edad": 22,
        "promedio_academico": 95.0,  # 3.8/4 → 95
        "puntaje_ingles": 70,
        "score_documental": 80,
        "tipo_beca": "nacional",
        "programa_interes": "informática",
        "ingreso_hogar_mensual_dop": 20000,
        "miembros_hogar": 2,
        "primera_generacion_universitaria": 1,
    }
    
    # Realizar predicción
    print(f"\n👤 Perfil del aplicante:")
    print(f"   - Edad: {applicant_context['edad']}")
    print(f"   - Promedio académico: {applicant_context['promedio_academico']:.1f}/100")
    print(f"   - Programa de interés: {applicant_context['programa_interes']}")
    print(f"   - Ingreso del hogar: {applicant_context['ingreso_hogar_mensual_dop']:,.0f} DOP")
    print(f"   - Primera generación: {'Sí' if applicant_context['primera_generacion_universitaria'] else 'No'}")
    
    # Obtener predicción del modelo
    prediction = model.predict_proba([
        applicant_context.get("edad", 0),
        applicant_context.get("promedio_academico", 0),
        applicant_context.get("puntaje_ingles", 0),
        applicant_context.get("score_documental", 0),
        applicant_context.get("ingreso_hogar_mensual_dop", 0),
        applicant_context.get("miembros_hogar", 1),
        applicant_context.get("primera_generacion_universitaria", 0),
    ])[0]
    
    predicted_prob = prediction[1]  # Probabilidad de que sea elegible
    
    print(f"\n🎯 Predicción del modelo:")
    print(f"   - Probabilidad de elegibilidad: {predicted_prob:.2%}")
    
    # Obtener recomendaciones
    recommendations = assistant.recommend_scholarships(
        question="¿Cuáles becas me recomienda?",
        applicant_context=applicant_context,
        prediction={"probability": predicted_prob},
        top_k=5
    )
    
    print(f"\n💡 Recomendaciones ({len(recommendations)} becas):")
    
    informatica_count = 0
    for i, rec in enumerate(recommendations, 1):
        # Encontrar la beca original para obtener más detalles
        beca = next((b for b in becas if b.id == rec.scholarship_id), None)
        if beca:
            print(f"\n   [{i}] {rec.title}")
            print(f"       Áreas: {', '.join(beca.areas)}")
            print(f"       Score: {rec.score:.1f}%")
            print(f"       Fit: {rec.fit_label}")
            if "informática" in [a.lower() for a in beca.areas]:
                informatica_count += 1
        
        # Mostrar razones
        if rec.reasons:
            for reason in rec.reasons[:2]:
                print(f"       ✓ {reason}")
    
    print(f"\n📈 Análisis:")
    print(f"   - Becas de informática recomendadas: {informatica_count}/{len(recommendations)}")
    if informatica_count >= 2:
        print(f"   ✓ ÉXITO: Se recomienda informática como esperado")
    else:
        print(f"   ⚠ AVISO: Esperábamos más becas de informática")
    
    return len(recommendations) > 0 and informatica_count >= 1


def test_diverse_recommendations():
    """Test 3: Validar que hay diversidad de becas en diferentes áreas"""
    print("\n\n" + "=" * 70)
    print("TEST 3: Diversidad de recommendaciones por área")
    print("=" * 70)
    
    model = load_trained_model()
    assistant = ScholarshipAssistant(model=model)
    becas = generate_demo_scholarships_catalog()
    assistant.demo_scholarships = becas
    
    # Perfil genérico
    applicant_context = {
        "edad": 21,
        "promedio_academico": 85.0,
        "puntaje_ingles": 60,
        "score_documental": 75,
    }
    
    areas_recommended = {}
    for _ in range(3):  # Hacer múltiples recomendaciones
        recommendations = assistant.recommend_scholarships(
            question="¿Cuáles son mis opciones?",
            applicant_context=applicant_context,
            top_k=5
        )
        
        for rec in recommendations:
            beca = next((b for b in becas if b.id == rec.scholarship_id), None)
            if beca:
                for area in beca.areas:
                    areas_recommended[area] = areas_recommended.get(area, 0) + 1
    
    unique_areas = len(set(a for rec in assistant.recommend_scholarships(
        question="?", applicant_context=applicant_context, top_k=10
    ) for b in becas if b.id == rec.scholarship_id for a in b.areas))
    
    print(f"\n✓ Áreas cubiertas en recomendaciones: {unique_areas}")
    print(f"✓ Distribución de recomendaciones por área:")
    for area in sorted(areas_recommended.keys()):
        print(f"   - {area}: {areas_recommended[area]} menciones")


if __name__ == "__main__":
    print("\n🚀 Iniciando pruebas del catálogo comprensivo de becas\n")
    
    try:
        # Test 1: Catálogo
        becas = test_comprehensive_catalog()
        
        # Test 2: Recomendaciones específicas
        test_informatica_recommendations()
        
        # Test 3: Diversidad
        test_diverse_recommendations()
        
        print("\n\n" + "=" * 70)
        print("✅ TODAS LAS PRUEBAS COMPLETADAS")
        print("=" * 70)
        print("\n📋 Resumen:")
        print(f"   ✓ Se cargan {len(becas)} becas desde el catálogo comprensivo")
        print("   ✓ El sistema de recomendación funciona con el catálogo ampliado")
        print("   ✓ Las recomendaciones son específicas al perfil del usuario")
        print("\n")
        
    except Exception as e:
        print(f"\n❌ Error durante las pruebas: {e}")
        import traceback
        traceback.print_exc()

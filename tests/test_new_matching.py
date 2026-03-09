"""Test rápido del nuevo sistema de matching de becas."""

import sys
from pathlib import Path

# Agregar parent dir al path
sys.path.insert(0, str(Path(__file__).resolve().parent))

# Test import
try:
    from becas_rd.scholarships_offerings import (
        ScholarshipOffer,
        generate_demo_scholarships_catalog,
        rank_scholarships_for_applicant,
        calculate_compatibility_score,
    )
    print("✅ Importación exitosa del módulo scholarships_offerings")
    
    # Generar catálogo
    scholarships = generate_demo_scholarships_catalog()
    print(f"✅ Generado catálogo de {len(scholarships)} becas demo")
    
    # Mostrar algunas becas
    print("\n📚 Primeras 3 becas en el catálogo:")
    for i, s in enumerate(scholarships[:3], 1):
        print(f"  {i}. {s.title}")
        print(f"     - Tipo: {s.type} | Nivel: {s.level}")
        print(f"     - Req. Promedio Mín: {s.min_average} | Req. Inglés: {s.min_english or 'N/A'}")
        print(f"     - Deadline: {s.deadline}\n")
    
    # Test con un perfil
    test_profile = {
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
    
    # Rankear becas
    ranked = rank_scholarships_for_applicant(
        applicant_profile=test_profile,
        scholarships=scholarships,
        prediction_probability=0.70,
        top_n=3,
    )
    
    print("🎯 TOP 3 BECAS RANQUEADAS PARA EL PERFIL:")
    print(f"   Estudiante grado, promedio {test_profile['promedio_academico']}, primera generación\n")
    
    for i, (scholarship, score) in enumerate(ranked, 1):
        score_pct = score * 100
        label = "🟢 EXCELENTE FIT" if score_pct >= 75 else "🟡 BUEN FIT" if score_pct >= 60 else "🟠 MODERADO"
        print(f"  {i}. {scholarship.title}")
        print(f"     Compatibilidad: {label} ({score_pct:.1f}%)\n")
    
    print("✅ SISTEMA DE MATCHING FUNCIONANDO CORRECTAMENTE")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()

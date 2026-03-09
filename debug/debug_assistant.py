#!/usr/bin/env python3
"""
Script de diagnóstico para identificar por qué el asistente no funciona correctamente
"""

import os
import sys
from pathlib import Path

print("=" * 80)
print("DIAGNÓSTICO: ASISTENTE DE BECAS")
print("=" * 80)

# ===== DIAGNOSIS 1: OpenAI API =====
print("\n[1] VERIFICANDO OPENAI API")
print("-" * 80)

api_key = os.getenv("OPENAI_API_KEY")
model = os.getenv("OPENAI_MODEL", "gpt-5-mini")

print(f"Modelo configurado: {model}")
print(f"API Key presente: {'✓ SÍ' if api_key else '✗ NO'}")
print(f"  Longitud: {len(api_key) if api_key else 0} caracteres")
print(f"  Prefix: {api_key[:20] + '...' if api_key else 'N/A'}")

if not api_key:
    print("\n⚠ PROBLEMA: OPENAI_API_KEY no está configurada")
    print("  Intenta: export OPENAI_API_KEY=tu-clave-aqui")
else:
    print("\n✓ API Key encontrada, intentando importar librería...")
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        print("✓ Cliente OpenAI inicializado correctamente")
    except Exception as e:
        print(f"✗ Error al inicializar OpenAI: {e}")

# ===== DIAGNOSIS 2: Catálogo de Becas =====
print("\n[2] VERIFICANDO CATÁLOGO DE BECAS")
print("-" * 80)

try:
    from becas_rd.scholarships_comprehensive import generate_comprehensive_scholarships_catalog
    from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog
    
    becas_comp = generate_comprehensive_scholarships_catalog()
    print(f"✓ Catálogo comprensivo: {len(becas_comp)} becas")
    
    becas_demo = generate_demo_scholarships_catalog()
    print(f"✓ Catálogo demo (nuevo): {len(becas_demo)} becas")
    
    areas = set()
    for beca in becas_demo:
        areas.update(beca.areas)
    print(f"  Áreas cubiertas: {sorted(areas)}")
    
except Exception as e:
    print(f"✗ Error cargando catálog: {e}")
    import traceback
    traceback.print_exc()

# ===== DIAGNOSIS 3: Asistente =====
print("\n[3] VERIFICANDO ASISTENTE")
print("-" * 80)

try:
    from becas_rd.assistant import ScholarshipAssistant
    
    docs_paths = ["docs/reglamento_becas_rd.md", "docs/faq_becas_rd.md"]
    assistant = ScholarshipAssistant(
        docs_paths,
        use_demo_scholarships=True,
    )
    
    print(f"✓ Asistente creado correctamente")
    print(f"  - use_demo_scholarships: {assistant.use_demo_scholarships}")
    print(f"  - demo_scholarships count: {len(assistant.demo_scholarships)}")
    print(f"  - llm_client: {'✓ Presente' if assistant.llm_client else '✗ Ausente (usará fallback local)'}")
    print(f"  - Modelo: {assistant.model}")
    
except Exception as e:
    print(f"✗ Error inicializando asistente: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

# ===== DIAGNOSIS 4: Test de Recomendaciones =====
print("\n[4] PROBANDO RECOMENDACIONES")
print("-" * 80)

try:
    # Test 1: Sin contexto
    print("\nTest 1: Sin contexto del usuario")
    recommendations = assistant.recommend_scholarships(
        question="¿Qué becas tengo disponibles?",
        applicant_context=None,
    )
    print(f"  Recomendaciones: {len(recommendations)}")
    if recommendations:
        for i, rec in enumerate(recommendations[:3], 1):
            print(f"    {i}. {rec.title} (score: {rec.score:.1f}%)")
    else:
        print("  ✗ SIN RECOMENDACIONES (problema!)")
    
    # Test 2: Con contexto informática
    print("\nTest 2: Con contexto - Informática")
    recommendations = assistant.recommend_scholarships(
        question="Soy licenciado en informática",
        applicant_context={
            "edad": 22,
            "promedio_academico": 95,
            "programa_interes": "informática",
            "puntaje_ingles": 70,
        },
    )
    print(f"  Recomendaciones: {len(recommendations)}")
    if recommendations:
        for i, rec in enumerate(recommendations[:3], 1):
            print(f"    {i}. {rec.title} (score: {rec.score:.1f}%)")
    else:
        print("  ✗ SIN RECOMENDACIONES")
    
    # Test 3: Respuesta completa
    print("\nTest 3: Respuesta completa del asistente")
    answer = assistant.answer(
        question="¿Qué becas me recomiendas?",
        applicant_context={
            "edad": 22,
            "promedio_academico": 85,
            "tipo_beca": "nacional",
        },
    )
    print(f"  Intent: {answer.intent}")
    print(f"  Provider: {answer.provider}")
    print(f"  Recomendaciones en response: {len(answer.recommendations)}")
    print(f"  Respuesta (primeros 150 chars):")
    print(f"    {answer.answer[:150]}...")
    
except Exception as e:
    print(f"✗ Error en test: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 80)
print("DIAGNÓSTICO COMPLETADO")
print("=" * 80)

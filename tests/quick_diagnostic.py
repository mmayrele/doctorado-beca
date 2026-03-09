#!/usr/bin/env python3
"""
Script simple para diagnosticar problemas del asistente
"""

import os
import sys

print("\n" + "=" * 80)
print("DIAGNÓSTICO RÁPIDO - ASISTENTE DE BECAS")
print("=" * 80)

# ===== CHECK 1: OpenAI API Key =====
print("\n[1] VERIFICANDO OpenAI API")

api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    print(f"✓ API Key encontrada: {api_key[:30]}...")
else:
    print("✗ API Key NO encontrada")
    print("\n  FIX - En PowerShell (Windows):")
    print("  $env:OPENAI_API_KEY='sk-proj-...'")
    print("\n  FIX - En WSL/Bash:")
    print("  export OPENAI_API_KEY='sk-proj-...'")
    print("  Luego verifica: echo $OPENAI_API_KEY")

# ===== CHECK 2: Librerías requeridas =====
print("\n[2] VERIFICANDO DEPENDENCIAS")

try:
    from openai import OpenAI
    print("✓ openai library disponible")
except ImportError:
    print("✗ openai library NO instalada")
    print("  FIX: pip install openai")
    sys.exit(1)

# ===== CHECK 3: Test del asistente =====
print("\n[3] TESTANDO ASISTENTE CON 200+ BECAS")

try:
    from becas_rd.assistant import ScholarshipAssistant
    from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog
    
    # Cargar becas
    becas = generate_demo_scholarships_catalog()
    print(f"✓ Catálogo cargado: {len(becas)} becas")
    
    # Crear asistente
    assistant = ScholarshipAssistant(
        ["docs/reglamento_becas_rd.md", "docs/faq_becas_rd.md"],
        use_demo_scholarships=True,
    )
    print(f"✓ Asistente creado")
    print(f"  - Demo scholarships: {len(assistant.demo_scholarships)} becas")
    print(f"  - LLM Client: {'✓ Activado' if assistant.llm_client else '✗ Desactivado (usará fallback)'}")
    
    # Test 1: SIN contexto
    print("\n  Test 1: Sin contexto del usuario")
    recs = assistant.recommend_scholarships(
        question="¿Qué becas tengo?",
        applicant_context=None,
    )
    print(f"    {len(recs)} recomendaciones obtenidas")
    if recs:
        print(f"    - {recs[0].title} (score: {recs[0].score:.0f}%)")
    
    # Test 2: CON contexto
    print("\n  Test 2: Con contexto (informática)")
    recs = assistant.recommend_scholarships(
        question="Soy de informática",
        applicant_context={
            "programa_interes": "informática",
            "edad": 22,
            "promedio_academico": 85,
        },
    )
    print(f"    {len(recs)} recomendaciones obtenidas")
    if recs:
        print(f"    - {recs[0].title} (score: {recs[0].score:.0f}%)")
    
    # Test 3: Respuesta completa
    print("\n  Test 3: Respuesta completa")
    answer = assistant.answer(
        question="¿Qué becas me recomiendas?",
        applicant_context={"edad": 22},
    )
    print(f"    Provider: {answer.provider}")
    print(f"    Intent: {answer.intent}")
    print(f"    Recomendaciones: {len(answer.recommendations)}")
    print(f"    Respuesta:")
    print(f"      {answer.answer[:100]}...")
    
    print("\n✓ TODOS LOS TESTS PASARON")
    
except Exception as e:
    print(f"\n✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 80)

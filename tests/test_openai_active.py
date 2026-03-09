#!/usr/bin/env python3
"""
Test simple para verificar que el asistente usa OpenAI.
"""

import os
from pathlib import Path
from becas_rd.assistant import ScholarshipAssistant

# Configurar variables
os.environ['OPENAI_API_KEY'] = os.getenv('OPENAI_API_KEY', '')
os.environ['OPENAI_MODEL'] = 'gpt-4o-mini'

print("=" * 80)
print("TEST: Verificar que el asistente usa OpenAI")
print("=" * 80)

# Crear asistente
docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(
    docs_paths=docs,
    use_demo_scholarships=True,
)

print(f"\n1. Cliente OpenAI: {assistant.llm_client}")
print(f"   Tipo: {type(assistant.llm_client)}")

if assistant.llm_client is not None:
    print("   ✓ OpenAI está configurado - El asistente usará OpenAI en lugar de fallback")
else:
    print("   ✗ OpenAI NO está configurado - El asistente usará fallback")

print(f"\n2. Modelo: {assistant.model}")

# Test de respuesta
print("\n3. Probando respuesta...")
print("-" * 80)

answer = assistant.respond(
    question="¿Qué becas hay disponibles para ingeniería?",
    applicant_context={"programa_interes": "ingeniería"}
)

print(f"Provider usado: {answer.provider}")
if answer.provider == "openai":
    print("✓ ¡El asistente está usando OpenAI!")
else:
    print(f"✗ El asistente está usando: {answer.provider}")

print("\nRespuesta:")
print(answer.answer[:200] + "..." if len(answer.answer) > 200 else answer.answer)

print("\n" + "=" * 80)

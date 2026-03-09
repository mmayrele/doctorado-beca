#!/usr/bin/env python3
"""
Test para verificar que las sugerencias se muestran en el mensaje del asistente.
"""

import os
from pathlib import Path
from becas_rd.assistant import ScholarshipAssistant

# Configurar variables
os.environ['OPENAI_API_KEY'] = os.getenv('OPENAI_API_KEY', '')
os.environ['OPENAI_MODEL'] = 'gpt-4o-mini'

print("=" * 80)
print("TEST: Verificar que las sugerencias se muestren en la respuesta")
print("=" * 80)

# Crear asistente
docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(
    docs_paths=docs,
    use_demo_scholarships=True,
)

# Hacer una pregunta
print("\n1. Haciendo pregunta al asistente...")
answer = assistant.answer(
    question="¿Qué becas hay para ingeniería?",
    applicant_context={"programa_interes": "ingeniería"}
)

# Verificar respuesta
print("\n2. Respuesta estructurada:")
print(f"   - Proveedor: {answer.provider}")
print(f"   - Intención: {answer.intent}")
print(f"   - Recomendaciones: {len(answer.recommendations)}")
print(f"   - Referencias: {len(answer.references)}")
print(f"   - Sugerencias: {len(answer.suggestions)}")

# Mostrar sugerencias
if answer.suggestions:
    print("\n3. Sugerencias que aparecerán en el chat:")
    for i, sug in enumerate(answer.suggestions, 1):
        print(f"   {i}. {sug}")
else:
    print("\n3. ⚠ No hay sugerencias")

# Convertir a dict como se hace en la API
print("\n4. JSON que envía la API:")
response_dict = answer.to_dict()
print(f"   - suggestions: {response_dict.get('suggestions', [])}")

print("\n" + "=" * 80)
print("✓ Test completado")
print("=" * 80)

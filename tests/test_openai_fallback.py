"""
Test fallback mejorado con OpenAI
"""
from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path('docs/reglamento_becas_rd.md'), Path('docs/faq_becas_rd.md')]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

print("=" * 80)
print("TEST: FALLBACK MEJORADO CON OPENAI")
print("=" * 80)

# Test: Ingeniero de 50 años
print("\n[TEST] Ingeniero de 50 años buscando maestría (edad fuera de rango típico)")
print("-" * 80)

test = {
    'question': 'Soy ingeniero civil con 50 años y 3.7 de promedio. Quiero una maestría en ingeniería.',
    'context': {'programa_interes': 'ingeniería', 'edad': 50, 'promedio_academico': 3.7}
}

print(f"Pregunta: {test['question']}")
print()

response = assistant.answer(
    question=test['question'],
    applicant_context=test['context']
)

print(f"Provider: {response.provider}")
print(f"Recomendaciones: {len(response.recommendations)}")
for i, rec in enumerate(response.recommendations, 1):
    print(f"\n{i}. {rec.title}")
    print(f"   Score: {rec.score:.1f}")
    print(f"   Fit Label: {rec.fit_label}")

print("\nRespuesta del sistema:")
print("-" * 80)
print(response.answer[:1000])
if len(response.answer) > 1000:
    print("...[truncado]")

print("\n" + "=" * 80)

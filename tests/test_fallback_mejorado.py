"""
Test fallback mejorado: recomendaciones más cercanas cuando no hay becas perfectas
"""
from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path('docs/reglamento_becas_rd.md'), Path('docs/faq_becas_rd.md')]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

print("=" * 80)
print("TEST: FALLBACK MEJORADO - OPCIONES MAS CERCANAS EN EL AREA")
print("=" * 80)

# Test: Usuario joven de enfermería (hay pocas opciones)
print("\n[TEST 1] Enfermera joven sin maestría disponible en enfermería")
print("-" * 80)

test1 = {
    'question': 'Soy enfermera con 22 años, quiero una maestría en enfermería',
    'context': {'programa_interes': 'enfermería', 'edad': 22, 'promedio_academico': 3.5}
}

recs = assistant.recommend_scholarships(
    question=test1['question'],
    applicant_context=test1['context']
)

print(f"Pregunta: {test1['question']}")
print(f"\nRecomendaciones encontradas: {len(recs)}")
for i, rec in enumerate(recs, 1):
    print(f"\n{i}. {rec.title}")
    print(f"   Score: {rec.score:.1f}")
    print(f"   Fit Label: {rec.fit_label}")
    print(f"   Razones:")
    for j, reason in enumerate(rec.reasons, 1):
        print(f"     - {reason}")
    if rec.gaps:
        print(f"   Limitaciones:")
        for gap in rec.gaps:
            print(f"     [LIMIT] {gap}")

# Test 2: Ingeniero de 50 años (fuera de rango de edad para muchas becas)
print("\n\n[TEST 2] Ingeniero de 50 años (edad fuera de rango típico)")
print("-" * 80)

test2 = {
    'question': 'Soy ingeniero civil con 50 años, quiero una maestría en ingeniería',
    'context': {'programa_interes': 'ingeniería', 'edad': 50, 'promedio_academico': 3.7}
}

recs = assistant.recommend_scholarships(
    question=test2['question'],
    applicant_context=test2['context']
)

print(f"Pregunta: {test2['question']}")
print(f"\nRecomendaciones encontradas: {len(recs)}")
for i, rec in enumerate(recs, 1):
    print(f"\n{i}. {rec.title}")
    print(f"   Score: {rec.score:.1f}")
    print(f"   Fit Label: {rec.fit_label}")
    print(f"   Razones:")
    for j, reason in enumerate(rec.reasons, 1):
        print(f"     - {reason}")
    if rec.gaps:
        print(f"   Limitaciones:")
        for gap in rec.gaps:
            print(f"     [LIMIT] {gap}")

print("\n" + "=" * 80)

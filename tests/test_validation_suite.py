"""
Test suite for scholarship recommendation fix
"""
from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path('docs/reglamento_becas_rd.md'), Path('docs/faq_becas_rd.md')]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

test_cases = [
    {
        'name': 'CS Professional - Maestría',
        'question': 'Soy graduado de ingeniería en informática, con 3.8/4 de índice, tengo 45 años, salario de 34000 pesos, quiero aplicar a una maestría en el área.',
        'context': {'programa_interes': 'ingeniería en informática', 'promedio_academico': 3.8, 'edad': 45},
        'expected': ['Ingeniería', 'Informática', 'Informática']  # Should NOT contain 'Salud'
    },
    {
        'name': 'Young Engineer - Grado',
        'question': 'Acabo de terminar bachillerato, quiero una beca de ingeniería',
        'context': {'programa_interes': 'ingeniería', 'edad': 18},
        'expected': ['Ingeniería']
    },
    {
        'name': 'Health Professional',
        'question': 'Soy enfermera y quiero una maestría en salud',
        'context': {'programa_interes': 'enfermería', 'edad': 35},
        'expected': ['Salud', 'Enfermería']
    }
]

print("=" * 80)
print("SCHOLARSHIP RECOMMENDATION VALIDATION TEST SUITE")
print("=" * 80)

for i, case in enumerate(test_cases, 1):
    print(f"\n[TEST {i}] {case['name']}")
    print(f"Question: {case['question'][:60]}...")
    
    # Test local (pre-OpenAI)
    recs_local = assistant.recommend_scholarships(
        question=case['question'],
        applicant_context=case['context']
    )
    
    print(f"  Local recommendations ({len(recs_local)}):")
    for j, rec in enumerate(recs_local, 1):
        is_match = any(keyword.lower() in rec.title.lower() for keyword in case['expected'])
        status = "OK" if is_match else "MISS"
        print(f"    [{status}] {j}. {rec.title[:50]}...")
    
    # Test with OpenAI (if available)
    try:
        resp_openai = assistant.answer(
            question=case['question'],
            applicant_context=case['context']
        )
        print(f"  OpenAI recommendations ({len(resp_openai.recommendations)}):")
        for j, rec in enumerate(resp_openai.recommendations, 1):
            is_match = any(keyword.lower() in rec.title.lower() for keyword in case['expected'])
            status = "OK" if is_match else "MISS"
            print(f"    [{status}] {j}. {rec.title[:50]}... (provider: {resp_openai.provider})")
    except Exception as e:
        print(f"  OpenAI test skipped: {type(e).__name__}")

print("\n" + "=" * 80)
print("TEST SUITE COMPLETE")
print("=" * 80)

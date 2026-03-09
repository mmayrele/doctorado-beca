from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path('docs/reglamento_becas_rd.md'), Path('docs/faq_becas_rd.md')]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

profile = {
    'programa_interes': 'ingeniería en informática',
    'edad': 25,
    'promedio_academico': 3.8
}

question = 'Soy graduado de ingeniería en informática, con 3.8/4 de índice, tengo 25 años, salario de 34000 pesos, quiero aplicar a una maestría en el área.'

response = assistant.answer(
    question=question,
    applicant_context=profile
)

print(f'Provider: {response.provider}')
print(f'Recommendations: {len(response.recommendations)}')
print()
print("=" * 80)
print("RESPUESTA DE OPENAI:")
print("=" * 80)
print(response.answer)

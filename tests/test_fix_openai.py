import os
from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

# Verificar que OpenAI está configurado
api_key = os.getenv('OPENAI_API_KEY', '')
model = os.getenv('OPENAI_MODEL', '')
print(f'OpenAI API Key: {api_key[:20]}...' if api_key else 'NO CONFIGURADA')
print(f'Model: {model}')
print()

docs = [Path('docs/reglamento_becas_rd.md'), Path('docs/faq_becas_rd.md')]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

# Test WITH OpenAI
response = assistant.answer(
    question='Soy graduado de ingeniería en informática, con 3.8/4 de índice, tengo 45 años, salario de 34000 pesos, quiero aplicar a una maestría en el área.',
    applicant_context={'programa_interes': 'ingeniería en informática', 'promedio_academico': 3.8, 'edad': 45}
)

print(f'Response type: {type(response).__name__}')
print(f'Provider: {response.provider}')
print(f'Recomendaciones: {len(response.recommendations)}')
for i, rec in enumerate(response.recommendations, 1):
    print(f'{i}. {rec.title} (score: {rec.score:.1f})')


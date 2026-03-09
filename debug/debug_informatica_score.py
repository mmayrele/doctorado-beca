from becas_rd.assistant import ScholarshipAssistant
from becas_rd.scholarships_offerings import calculate_compatibility_score
from pathlib import Path

docs = [Path('docs/reglamento_becas_rd.md'), Path('docs/faq_becas_rd.md')]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

profile = {
    'edad': 45,
    'programa_interes': 'ingeniería en informática',
    'promedio_academico': 3.8,
}

# Buscar becas de informática
informatica_schools = [s for s in assistant.demo_scholarships 
                       if any('informatic' in a.lower() for a in s.areas)][:5]

total_informatica = sum(1 for s in assistant.demo_scholarships if any('informatic' in a.lower() for a in s.areas))
print(f'Total becas informática encontradas en catálogo: {total_informatica}')
print()
print('Primeras 5 becas de informática:')
for s in informatica_schools:
    score = calculate_compatibility_score(profile, s)
    print(f'  {s.title}')
    print(f'    min_age: {s.min_age}, max_age: {s.max_age}')
    print(f'    type: {s.type}')
    print(f'    score: {score}')
    print()

# Ahora ver qué pasa con las de salud
salud_schools = [s for s in assistant.demo_scholarships 
                 if any('salud' in a.lower() for a in s.areas)][:3]

print(f'\nTotal becas salud encontradas: {sum(1 for s in assistant.demo_scholarships if any("salud" in a.lower() for a in s.areas))}')
print('\nPrimeras 3 becas de salud:')
for s in salud_schools:
    score = calculate_compatibility_score(profile, s)
    print(f'  {s.title}')
    print(f'    min_age: {s.min_age}, max_age: {s.max_age}')
    print(f'    score: {score}')
    print()

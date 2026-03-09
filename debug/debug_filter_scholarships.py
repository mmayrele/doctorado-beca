from becas_rd.assistant import ScholarshipAssistant, _extract_interest_terms
from pathlib import Path

docs = [Path('docs/reglamento_becas_rd.md'), Path('docs/faq_becas_rd.md')]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

profile = {
    'programa_interes': 'ingeniería en informática',
    'promedio_academico': 3.8,
    'edad': 45
}

question = 'Soy graduado de ingeniería en informática, con 3.8/4 de índice, tengo 45 años, salario de 34000 pesos, quiero aplicar a una maestría en el área.'

# Simular el filtrado que hace recommend_scholarships
carrera_interes = str(profile.get('programa_interes') or profile.get('tipo_beca') or '').lower().strip()
interest_terms = _extract_interest_terms(question, profile)

print(f'carrera_interes: "{carrera_interes}"')
print(f'interest_terms: {interest_terms}')

# Filtrar
relevant = []
seen_ids = set()

for scholarship in assistant.demo_scholarships:
    combined_text = ' '.join(
        scholarship.areas + scholarship.keywords + [scholarship.title.lower()]
    ).lower()
    
    # Buscar coincidencia con intereses del perfil (por PALABRAS)
    if carrera_interes:
        profile_words = [w.strip() for w in carrera_interes.lower().split() if len(w.strip()) > 2]
        if any(word in combined_text for word in profile_words):
            relevant.append(scholarship)
            seen_ids.add(scholarship.id)
            continue
    
    # Buscar coincidencia con términos de dominio
    generic_words = {'dame', 'becas', 'quiero', 'cual', 'cuales', 'which', 'what', 'esto', 'eso', 'que', 'para', 'sobre', 'busco', 'tengo'}
    domain_terms = [t for t in interest_terms if t.lower() not in generic_words and len(t) > 4]
    for term in domain_terms:
        if term.lower() in combined_text and scholarship.id not in seen_ids:
            relevant.append(scholarship)
            seen_ids.add(scholarship.id)
            break

print(f'\nBecas filtradas: {len(relevant)}')
for s in relevant[:5]:
    print(f'  - {s.title}')
    print(f'    max_age: {s.max_age}')
    print(f'    areas: {s.areas}')
    print()

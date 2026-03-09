#!/usr/bin/env python
"""Debug: qué términos se extraen de la pregunta"""
import os
import re

os.environ['OPENAI_API_KEY'] = 'sk-proj-test'
os.environ['OPENAI_MODEL'] = 'gpt-4o-mini'

import sys
sys.path.insert(0, 'becas_rd')

from becas_rd.assistant import _extract_interest_terms, _normalize_text

question = "Soy graduado de ingeniería en informática, con 3.8/4 de índice, tengo 25 años, salario de 34000 pesos, quiero aplicar a una maestría en el área."
applicant_context = {
    "edad": 25,
    "promedio_academico": 3.8,
    "ingreso_hogar_mensual_dop": 34000,
}

print("=" * 80)
print("DEBUG: Extracción de términos de interés")
print("=" * 80)
print(f"Question: {question}\n")

terms = _extract_interest_terms(question, applicant_context)
print(f"Todos los términos extraídos ({len(terms)}): {terms}\n")

generic_words = {"dame", "becas", "quiero", "cual", "cuales", "which", "what", "esto", "eso", "que", "para", "sobre", "busco", "tengo"}
domain_terms = [t for t in terms if t.lower() not in generic_words and len(t) > 4]
print(f"Domain terms (sin genéricos, >4 chars) ({len(domain_terms)}): {domain_terms}\n")

print("Buscando en becas de INFORMÁTICA:")
print("-" * 40)

from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog
scholarships = generate_demo_scholarships_catalog()

# Buscar becas de informática
informatica_scholarships = [s for s in scholarships if "informática" in " ".join(s.areas).lower()]
print(f"Total becas informática: {len(informatica_scholarships)}\n")

for scholarship in informatica_scholarships[:3]:
    print(f"\nBeca: {scholarship.title}")
    print(f"  Áreas: {scholarship.areas}")
    print(f"  Keywords: {scholarship.keywords}")
    combined = " ".join(scholarship.areas + scholarship.keywords + [scholarship.title.lower()]).lower()
    print(f"  Combined text: {combined[:80]}...")
    
    # Buscar si algún término de domain_terms está en combined
    found = []
    for term in domain_terms:
        if term.lower() in combined:
            found.append(term)
    print(f"  Términos encontrados: {found}")

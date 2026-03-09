#!/usr/bin/env python3
"""Debug the informatica filtering"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import _extract_interest_terms
from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog

print("="*60)
print("DEBUG: Interest term extraction")
print("="*60)

question = "dame las becas de informática o tecnología"
interest_terms = _extract_interest_terms(question, None)
print(f"Question: {question}")
print(f"Extracted interest terms: {interest_terms}")

print("\n" + "="*60)
print("DEBUG: Catalog inspection")
print("="*60)

catalog = generate_demo_scholarships_catalog()
print(f"Total scholarships: {len(catalog)}")

# Find informatica scholarships
informatica_found = []
medicina_found = []

for scholarship in catalog:
    all_text = " ".join(
        scholarship.areas + scholarship.keywords + [scholarship.title.lower()]
    ).lower()
    
    if "informát" in all_text or "tecnolog" in all_text or "software" in all_text or "programac" in all_text:
        informatica_found.append(scholarship)
    
    if "medicin" in all_text or "formación futura doctor" in scholarship.title.lower():
        medicina_found.append(scholarship)

print(f"\nInformatica scholarships in catalog: {len(informatica_found)}")
for s in informatica_found[:3]:
    print(f"  - {s.title}")
    print(f"    Areas: {s.areas}")
    print(f"    Keywords: {s.keywords}")

print(f"\nMedicina scholarships in catalog: {len(medicina_found)}")
for s in medicina_found[:3]:
    print(f"  - {s.title}")
    print(f"    Areas: {s.areas}")

print("\n" + "="*60)
print("DEBUG: Filtering logic test")
print("="*60)

# Test filtering manually
relevant = []
seen_ids = set()

for scholarship in catalog:
    if scholarship.id in seen_ids:
        continue
    
    combined_text = " ".join(
        scholarship.areas + scholarship.keywords + [scholarship.title.lower()]
    ).lower()
    
    # Check for informatica keywords
    for term in interest_terms:
        if term.lower() in combined_text:
            relevant.append(scholarship)
            seen_ids.add(scholarship.id)
            print(f"✓ Match '{term}' in: {scholarship.title[:50]}")
            break

print(f"\nTotal matches: {len(relevant)}")
print("\nMatched scholarships:")
for s in relevant[:5]:
    print(f"  - {s.title}")

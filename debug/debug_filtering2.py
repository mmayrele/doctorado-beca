#!/usr/bin/env python3
"""Debug the informatica filtering with fixed logic"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import _extract_interest_terms
from becas_rd.scholarships_offerings import generate_demo_scholarships_catalog

print("="*60)
print("DEBUG: Interest term extraction with filtering")
print("="*60)

question = "dame las becas de informática o tecnología"
interest_terms = _extract_interest_terms(question, None)
print(f"Question: {question}")
print(f"Extracted interest terms (raw): {interest_terms}")

# Apply the same filtering as the assistant
generic_words = {"dame", "becas", "quiero", "cual", "cuales", "which", "what", "esto", "eso", "que", "para", "sobre", "busco", "tengo"}
domain_interest_terms = [t for t in interest_terms if t.lower() not in generic_words and len(t) > 4]

print(f"Domain-specific terms (filtered): {domain_interest_terms}")

print("\n" + "="*60)
print("DEBUG: Filtering logic test")
print("="*60)

# Test filtering manually with domain terms only
catalog = generate_demo_scholarships_catalog()
relevant = []
seen_ids = set()

for scholarship in catalog:
    if scholarship.id in seen_ids:
        continue
    
    combined_text = " ".join(
        scholarship.areas + scholarship.keywords + [scholarship.title.lower()]
    ).lower()
    
    # Check for domain terms only
    for term in domain_interest_terms:
        if term.lower() in combined_text:
            relevant.append(scholarship)
            seen_ids.add(scholarship.id)
            print(f"✓ Match '{term}' in: {scholarship.title}")
            break

print(f"\nTotal matches: {len(relevant)}")
print("\nMatched scholarships:")
for s in relevant[:5]:
    title = s.title
    areas = ", ".join(s.areas) if s.areas else "N/A"
    print(f"  - {title}")
    print(f"    Areas: {areas}")

# Verify they're all informatica
informatica_count = 0
wrong_count = 0
for s in relevant:
    text = " ".join(s.areas + s.keywords).lower()
    if "informát" in text or "tecnolog" in text or "programac" in text:
        informatica_count += 1
    else:
        wrong_count += 1
        print(f"\n✗ WRONG AREA: {s.title}")

print(f"\n{'='*60}")
print(f"✓ Informatica matches: {informatica_count}")
print(f"✗ Wrong area: {wrong_count}")
if wrong_count == 0:
    print("✓✓✓ SUCCESS: All matches are informatica!")

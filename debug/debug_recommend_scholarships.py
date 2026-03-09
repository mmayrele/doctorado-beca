#!/usr/bin/env python3
"""Debug recommend_scholarships step by step"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import ScholarshipAssistant, _extract_interest_terms
from pathlib import Path

docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

question = "dame las becas de informática o tecnología"

# Extract interest terms
interest_terms = _extract_interest_terms(question, None)
print(f"Raw interest terms: {interest_terms}")

# Filter to domain terms
generic_words = {"dame", "becas", "quiero", "cual", "cuales", "which", "what", "esto", "eso", "que", "para", "sobre", "busco", "tengo"}
domain_interest_terms = [t for t in interest_terms if t.lower() not in generic_words and len(t) > 4]
print(f"Domain interest terms: {domain_interest_terms}")

# Manually do the filtering
print(f"\nDemo scholarships: {len(assistant.demo_scholarships)}")

relevant = []
for sch in assistant.demo_scholarships:
    combined = " ".join(
        sch.areas + sch.keywords + [sch.title.lower()]
    ).lower()
    
    for term in domain_interest_terms:
        if term.lower() in combined:
            relevant.append(sch)
            print(f"✓ Matched: {sch.title}")
            break

print(f"\nTotal filtered: {len(relevant)}")

# Now call the actual function
print("\n" + "="*60)
print("Actual recommend_scholarships output:")
print("="*60)
recs = assistant.recommend_scholarships(
    question=question,
    applicant_context=None,
    top_k=5
)

for r in recs[:3]:
    print(f"- {r.title}")

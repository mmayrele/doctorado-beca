#!/usr/bin/env python3
"""Test informatica filtering with the full assistant"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

# Create assistant
docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

print("="*60)
print("TEST: Query for informatica/technology scholarships")
print("="*60)

question = "dame las becas de informática o tecnología"
recommendations = assistant.recommend_scholarships(
    question=question,
    applicant_context=None,  # No profile context
    top_k=5
)

print(f"\nQuery: {question}")
print(f"Number of recommendations: {len(recommendations)}")
print("\nRecommended scholarships:")
for i, rec in enumerate(recommendations, 1):
    print(f"{i}. {rec.title} (score: {rec.score:.1f}, fit: {rec.fit_label})")

# Check correctness
informatica_count = 0
for rec in recommendations:
    rec_text = rec.title.lower()
    if any(kw in rec_text for kw in ["informát", "tecnolog", "software", "programac", "sistemas", "ingeniería de sistemas"]):
        informatica_count += 1

print("\n" + "="*60)
print(f"Results: {informatica_count}/{len(recommendations)} are informatica/tech scholarships")
if informatica_count > 0 and informatica_count >= len(recommendations) - 1:  # Allow for fallback
    print("✓✓✓ SUCCESS!")
else:
    print("✗✗✗ Still has wrong recommendations")

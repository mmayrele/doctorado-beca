#!/usr/bin/env python3
"""Test the complete system with filtering fix"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

print("="*70)
print("COMPLETE SYSTEM TEST (with OpenAI fix)")
print("="*70)

# Test the complete answer() method which calls recommend_scholarships()
question = "dame las becas de informática o tecnología"

answer = assistant.answer(
    question=question,
    applicant_context=None,
)

print(f"\nQuery: {question}")
print(f"\nProvider: {answer.provider}")
print(f"Intent: {answer.intent}")

print(f"\nRecommendations ({len(answer.recommendations)} total):")
for rec in answer.recommendations:
    print(f"  - {rec.title} ({rec.fit_label})")
    if rec.reasons:
        print(f"    Reason: {rec.reasons[0][:80]}")

print(f"\nAssistant Answer:")
# Print first 300 chars
answer_preview = answer.answer[:300] if len(answer.answer) > 300 else answer.answer
print(f"  {answer_preview}{'...' if len(answer.answer) > 300 else ''}")

# Verify the recommendations are actually informatica
informatica_count = 0
for rec in answer.recommendations:
    if any(kw in rec.title.lower() for kw in ["informát", "tecnolog", "software", "programac"]):
        informatica_count += 1

print(f"\n{'='*70}")
print(f"✓ Informatica recommendations: {informatica_count}/{len(answer.recommendations)}")

if informatica_count > 0:
    print("✓✓✓ SUCCESS: System correctly filters informatica becas!")
else:
    print("✗✗✗ FAILURE: Still not filtering correctly")

#!/usr/bin/env python3
"""Test that informatica query filters correctly"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

# Create assistant with demo scholarships
docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

print("="*60)
print("TEST: Query for informatica/technology scholarships")
print("="*60)

# Test 1: Query from question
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
    if rec.areas:
        print(f"   Areas: {rec.areas}")

# Check if recommendations are from informática area
informatica_count = 0
wrong_area_count = 0
wrong_scholarships = []

for rec in recommendations:
    rec_text = rec.title.lower()
    # Check for informatica/technology keywords
    if any(kw in rec_text for kw in ["informát", "tecnolog", "software", "programac", "sistemas", "ti", "developer", "ingeniería"]):
        informatica_count += 1
    else:
        wrong_area_count += 1
        wrong_scholarships.append(rec.title)

print("\n" + "="*60)
print("RESULTS:")
print("="*60)
print(f"✓ Informatica/Technology scholarships: {informatica_count}")
print(f"✗ Wrong area scholarships: {wrong_area_count}")

if wrong_scholarships:
    print(f"\nWrong area found:")
    for title in wrong_scholarships:
        print(f"  - {title}")

if informatica_count > 0 and wrong_area_count == 0:
    print("\n✓✓✓ SUCCESS: All recommendations are informatica scholarships!")
else:
    print(f"\n✗✗✗ FAILURE: Expected all informatica, got {informatica_count}/{len(recommendations)}")

print("\n")

# Test 2: Second query for medicina to verify it still filters correctly
print("="*60)
print("TEST 2: Query for medicina/health scholarships")
print("="*60)

question2 = "quiero becas de medicina o salud"
recommendations2 = assistant.recommend_scholarships(
    question=question2,
    applicant_context=None,
    top_k=5
)

print(f"\nQuery: {question2}")
print(f"Number of recommendations: {len(recommendations2)}")
print("\nRecommended scholarships:")
for i, rec in enumerate(recommendations2, 1):
    print(f"{i}. {rec.title} (score: {rec.score:.1f})")

# Check if recommendations are from medicina area
medicina_count = 0
for rec in recommendations2:
    rec_text = rec.title.lower()
    if any(kw in rec_text for kw in ["medicina", "salud", "enfermería", "odontología", "farmacia", "psicología", "nutrición"]):
        medicina_count += 1

print(f"\n✓ Medicina/Health scholarships found: {medicina_count}/{len(recommendations2)}")

if medicina_count > 0:
    print("✓✓✓ SUCCESS: Health query correctly filters to health scholarships!")
else:
    print("✗✗✗ FAILURE: Health query should find health scholarships")

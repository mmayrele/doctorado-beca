#!/usr/bin/env python3
"""Test that 'no scholarships available' message shows correctly"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

print("="*70)
print("TEST: No scholarships available message")
print("="*70)

# Test 1: Query for informatica (should work)
print("\n[TEST 1] Query: 'becas de informática'")
answer1 = assistant.answer(question="becas de informática", applicant_context=None)
print(f"Recommendations: {len(answer1.recommendations)}")
if answer1.recommendations:
    print(f"First recommendation: {answer1.recommendations[0].title}")
print(f"Answer preview: {answer1.answer[:100]}...")

# Test 2: Query for something that doesn't exist (should show "no disponibles")
print("\n[TEST 2] Query: 'becas de astrología' (no existe)")
answer2 = assistant.answer(question="becas de astrología", applicant_context=None)
print(f"Recommendations: {len(answer2.recommendations)}")
if answer2.recommendations:
    print(f"First rec: {answer2.recommendations[0].title}")
else:
    print("No recommendations (as expected)")
print(f"Answer: {answer2.answer}")

# Test 3: Query generic without keywords (should ask for more data)
print("\n[TEST 3] Query: 'hola' (sin área específica)")
answer3 = assistant.answer(question="hola", applicant_context=None)
print(f"Recommendations: {len(answer3.recommendations)}")
print(f"Answer: {answer3.answer}")

print("\n" + "="*70)
if "no tenemos becas" in answer2.answer.lower() or "no disponibles" in answer2.answer.lower():
    print("✓✓✓ SUCCESS: Shows 'no disponibles' for non-existent area!")
else:
    print("✗ FAILED: Should show 'no disponibles' message")

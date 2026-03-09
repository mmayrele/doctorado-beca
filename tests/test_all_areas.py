#!/usr/bin/env python3
"""Comprehensive test of the filtering fix"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

test_cases = [
    ("dame las becas de informática o tecnología", ["informát", "tecnolog", "programac", "sistemas"]),
    ("quiero becas de medicina o salud", ["medicin", "salud", "enferm", "odontolog", "farmac"]),
    ("becas de educación", ["educación", "maestro", "docent", "pedagog"]),
    ("becas de derecho", ["derecho", "justicia", "legal"]),
    ("becas de ingeniería civil", ["ingeniería", "civil", "construcción"]),
]

print("="*70)
print("COMPREHENSIVE FILTERING TEST")
print("="*70)

all_pass = True
for query, expected_keywords in test_cases:
    recs = assistant.recommend_scholarships(
        question=query,
        applicant_context=None,
        top_k=3
    )
    
    correct_count = 0
    for rec in recs:
        rec_text = rec.title.lower()
        for kw in expected_keywords:
            if kw in rec_text:
                correct_count += 1
                break
    
    status = "✓" if correct_count > 0 else "✗"
    print(f"\n{status} Query: {query}")
    print(f"  Expected keywords: {expected_keywords}")
    print(f"  Recommendations ({correct_count}/{len(recs)} correct):")
    for r in recs[:2]:
        correct_marker = "✓" if any(kw in r.title.lower() for kw in expected_keywords) else "✗"
        print(f"    {correct_marker} {r.title}")
    
    if correct_count == 0:
        all_pass = False
        print(f"    ✗✗✗ FAIL: No correct recommendations!")

print("\n" + "="*70)
if all_pass:
    print("✓✓✓ ALL TESTS PASSED!")
else:
    print("✗✗✗ SOME TESTS FAILED!")
print("="*70)

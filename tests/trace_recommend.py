#!/usr/bin/env python3
"""Trace the exact execution of recommend_scholarships"""
import sys
sys.path.insert(0, ".")

from becas_rd.assistant import ScholarshipAssistant, _extract_interest_terms
from pathlib import Path

# Monkey-patch recommend_scholarships to add debugging
original_recommend = ScholarshipAssistant.recommend_scholarships

def debug_recommend(self, question, applicant_context=None, prediction=None, selected_convocation_id=None, top_k=5):
    profile = applicant_context or {}
    print(f"\n[DEBUG] recommend_scholarships called")
    print(f"  Question: {question}")
    print(f"  Profile: {profile}")
    print(f"  use_demo_scholarships: {self.use_demo_scholarships}")
    print(f"  demo_scholarships available: {len(self.demo_scholarships) if self.demo_scholarships else 0}")
    
    if self.use_demo_scholarships and self.demo_scholarships:
        carrera_interes = str(profile.get("programa_interes") or profile.get("tipo_beca") or "").lower().strip()
        print(f"  carrera_interes: '{carrera_interes}'")
        
        interest_terms = _extract_interest_terms(question, applicant_context)
        print(f"  interest_terms (raw): {interest_terms}")
        
        generic_words = {"dame", "becas", "quiero", "cual", "cuales", "which", "what", "esto", "eso", "esto", "que", "para", "sobre", "busco", "tengo"}
        domain_interest_terms = [t for t in interest_terms if t.lower() not in generic_words and len(t) > 4]
        print(f"  domain_interest_terms: {domain_interest_terms}")
        
        if carrera_interes or domain_interest_terms:
            print(f"  -> Will filter by domain terms")
            relevant_count = 0
            for sch in self.demo_scholarships:
                combined = " ".join(sch.areas + sch.keywords + [sch.title.lower()]).lower()
                for term in domain_interest_terms:
                    if term.lower() in combined:
                        relevant_count += 1
                        break
            print(f"  -> Found {relevant_count} relevant scholarships")
        else:
            print(f"  -> No filtering will be applied")
    
    # Call the original function
    return original_recommend(self, question, applicant_context, prediction, selected_convocation_id, top_k)

ScholarshipAssistant.recommend_scholarships = debug_recommend

# Now test
docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

question = "dame las becas de informática o tecnología"
recs = assistant.recommend_scholarships(
    question=question,
    applicant_context=None,
    top_k=5
)

print(f"\n[RESULT] Recommendations:")
for r in recs[:3]:
    print(f"  - {r.title}")

#!/usr/bin/env python3
"""Debug OpenAI integration"""
import sys
import os
sys.path.insert(0, ".")

# Asegurar que el modelo sea válido
os.environ["OPENAI_MODEL"] = "gpt-4o-mini"

from becas_rd.assistant import ScholarshipAssistant
from pathlib import Path

docs = [Path("docs/reglamento_becas_rd.md"), Path("docs/faq_becas_rd.md")]
assistant = ScholarshipAssistant(docs_paths=docs, use_demo_scholarships=True)

print("Assistant created successfully")
print(f"LLM client: {assistant.llm_client}")
print(f"LLM model: {assistant.model}")
print(f"Expected model: gpt-4o-mini")

# Test with OpenAI disabled
api_key = os.getenv("OPENAI_API_KEY")
print(f"\nOpenAI API key set: {bool(api_key)}")

if not api_key:
    print("✓ No OpenAI API key - using local fallback only")
else:
    print(f"✓ OpenAI API key found (first 10 chars: {api_key[:10]}...)")
    
    # Try to call answer
    try:
        answer = assistant.answer(
            question="dame las becas de informática",
            applicant_context=None
        )
        print(f"\n✓ Answer generated successfully")
        print(f"Provider: {answer.provider}")
        print(f"Answer preview: {answer.answer[:100]}...")
    except Exception as e:
        print(f"\n✗ Error generating answer: {e}")
        import traceback
        traceback.print_exc()

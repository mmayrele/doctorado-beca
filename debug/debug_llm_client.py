#!/usr/bin/env python3
"""Debug LLM client creation"""
import os

api_key = os.getenv("OPENAI_API_KEY")
print(f"API key from env: {bool(api_key)}")

if not api_key:
    print("No API key found!")
else:
    print(f"API key (first 20 chars): {api_key[:20]}...")
    
    try:
        from openai import OpenAI
        print("✓ OpenAI package imported successfully")
        
        client = OpenAI(api_key=api_key)
        print(f"✓ OpenAI client created: {client}")
        
    except ImportError as e:
        print(f"✗ Import error: {e}")
    except Exception as e:
        print(f"✗ Error creating OpenAI client: {e}")
        import traceback
        traceback.print_exc()

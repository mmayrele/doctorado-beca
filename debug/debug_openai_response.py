#!/usr/bin/env python3
import os
from openai import OpenAI

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("❌ API key not found")
    exit(1)

client = OpenAI(api_key=api_key)

print(f"Using API key: {api_key[:20]}...")
print(f"Model: gpt-5-mini\n")

try:
    response = client.chat.completions.create(
        model="gpt-5-mini",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say hello"}
        ],
        max_completion_tokens=100,
    )
    
    print("✓ API Call succeeded!")
    print(f"Response object: {response}")
    print(f"\nResponse choices: {response.choices}")
    print(f"First choice: {response.choices[0] if response.choices else 'NO CHOICES'}")
    
    if response.choices:
        choice = response.choices[0]
        print(f"Message: {choice.message}")
        print(f"Content: '{choice.message.content}'")
        print(f"Content length: {len(choice.message.content) if choice.message.content else 0}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print(f"Error type: {type(e).__name__}")

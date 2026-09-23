# HOW TO RUN THIS TEST:
# 1. Set the GEMINI_API_KEY or GOOGLE_API_KEY environment variable with your API key.
# 2. Run this script directly: python tests/prompt_experiment.py

import os
import sys
from google.genai import types
from google import genai

def run_experiment():
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY or GOOGLE_API_KEY environment variable is not set.")
        sys.exit(1)
        
    client = genai.Client(api_key=api_key)
    prompt = "Rewrite this medical jargon into plain English for a patient: 'Patient presents with acute pharyngitis and is prescribed a 7-day course of antibiotics.'"
    
    print("==================================================")
    print("EXACT MATCH EXPERIMENT (Running 3 times)")
    print("==================================================")
    expected = "You have a sudden, severe sore throat and must take antibiotics for one week."
    
    for i in range(1, 4):
        response = client.models.generate_content(
            model='gemini-3.1-flash-lite',
            contents=[types.Part.from_text(text=prompt)]
        )
        text = response.text.strip()
        print(f"Run {i}:")
        print(f"Output: {text}")
        try:
            assert text == expected
            print("Assertion: PASSED")
        except AssertionError:
            print("Assertion: FAILED (Expected exact match)")
        print("-" * 50)
        
    print("\n==================================================")
    print("SUBSTRING MATCH EXPERIMENT (Running 3 times)")
    print("==================================================")
    for i in range(1, 4):
        response = client.models.generate_content(
            model='gemini-3.1-flash-lite',
            contents=[types.Part.from_text(text=prompt)]
        )
        text = response.text.strip()
        print(f"Run {i}:")
        print(f"Output: {text}")
        try:
            assert "sore throat" in text.lower()
            assert "antibiotics" in text.lower()
            assert "7 days" in text.lower() or "week" in text.lower()
            print("Assertion: PASSED")
        except AssertionError:
            print("Assertion: FAILED")
        print("-" * 50)

if __name__ == "__main__":
    run_experiment()

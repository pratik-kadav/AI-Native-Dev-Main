# Usage: PYTHONPATH=. ./venv/bin/python3 scripts/doc_consistency_checker.py <path_to_md_file>
# OR if you are in venv - PYTHONPATH=. python3 scripts/doc_consistency_checker.py <path_to_md_file>
# Ensure GOOGLE_API_KEY is set in your environment or .env file

import os
import sys
import json
import subprocess
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env
load_dotenv()

# Initialize client
client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

# 1. Parser: Unchanged, but explicitly requests keywords alongside claims
def extract_claims_and_keywords(doc_content):
    prompt = f"""
    Extract all technical claims, invariants, and implementation promises from the following documentation.
    For each claim, provide 2-3 specific code keywords (like function names, variables, or error types) to locate it in a codebase.
    
    Return JSON format:
    {{"claims": [{{"text": "Cancellation is atomic.", "keywords": ["cancel", "atomic", "abort"]}}]}}
    
    DOCUMENTATION:
    {doc_content}
    """
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=[types.Part.from_text(text=prompt)],
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    return json.loads(response.text).get("claims", [])

# 2. Optimized Retriever: Targeted grep per claim
def retrieve_context_for_claim(keywords):
    if not keywords:
        return ""
    
    # Safely construct an OR regex pattern for grep: (keyword1|keyword2)
    escaped_keywords = [k.replace('"', '') for k in keywords if k]
    pattern = "|".join(escaped_keywords)
    
    print(f"  Searching codebase for pattern: {pattern}")
    
    # -C 2 grabs 2 lines of context around matches so the LLM gets context
    result = subprocess.run(
        ["grep", "-rn", "-C", "2", "--include=*.py", "-E", pattern, "app/"],
        capture_output=True, text=True
    )
    return result.stdout

# 3. Verifier: Evaluates each claim independently with its matched context
def verify_claim(claim_text, context):
    if not context.strip():
        return {"verdict": "UNVERIFIABLE", "rationale": "No relevant code references found in app/ directory."}

    prompt = f"""
    Verify the following technical claim against the provided codebase snippet context.
    Provide a verdict: VERIFIED, CONTRADICTION, or UNVERIFIABLE.
    
    CLAIM:
    {claim_text}
    
    CODE CONTEXT MATCHES:
    {context[:8000]}
    
    Return JSON format:
    {{"verdict": "...", "rationale": "..."}}
    """
    response = client.models.generate_content(
        model='gemini-3.1-flash-lite',
        contents=[types.Part.from_text(text=prompt)],
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    return json.loads(response.text)

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 scripts/doc_consistency_checker.py <doc_path>")
        sys.exit(1)
    
    doc_path = sys.argv[1]
    if not doc_path.endswith('.md'):
        print(f"Error: {doc_path} is not a markdown file.")
        sys.exit(1)
    
    with open(doc_path, 'r') as f:
        doc_content = f.read()

    print("Parsing claims and identifying search keywords...")
    claims_data = extract_claims_and_keywords(doc_content)
    
    final_findings = []
    has_contradiction = False

    print(f"Processing {len(claims_data)} claims...")
    for item in claims_data:
        claim_text = item["text"]
        keywords = item["keywords"]
        
        print(f"\n[Evaluating]: {claim_text}")
        context = retrieve_context_for_claim(keywords)
        
        finding = verify_claim(claim_text, context)
        finding["claim"] = claim_text
        final_findings.append(finding)
        
        print(f"Verdict: {finding['verdict']}")
        if finding["verdict"] == "CONTRADICTION":
            has_contradiction = True
            
    # Print clean final report
    print("\n=== FINAL REPORT ===")
    print(json.dumps({"findings": final_findings}, indent=2))
    
    if has_contradiction:
        print("\n❌ CI/CD Failure: Documentation contradictions found with the codebase.")
        sys.exit(1)
    else:
        print("\n✅ Verification passed.")

if __name__ == "__main__":
    main()

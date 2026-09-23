import os
from google.genai import types
from app.services.ai_service import client

# Sample clinical notes for local exploration
SAMPLE_NOTES = [
    {
        "id": "note1",
        "content": "Patient presents with hypertension. BP 150/95. Prescribed Lisinopril 10mg daily. Follow-up in 2 weeks to monitor BP."
    },
    {
        "id": "note2",
        "content": "Patient reports persistent cough for 2 weeks. Lung sounds clear. Likely viral bronchitis. Recommend rest, increased fluid intake, and over-the-counter cough suppressant. Return if symptoms worsen."
    }
]

def run_local_prompt_exploration(prompt_filename):
    prompt_path = os.path.join("prompts", "API-prompts", prompt_filename)
    with open(prompt_path, "r") as f:
        prompt_template = f.read()
    
    for note in SAMPLE_NOTES:
        print(f"\n--- Processing {note['id']} with {prompt_filename} ---")
        
        prompt = prompt_template.format(medical_note=note["content"])
        
        response = client.models.generate_content(
            model='gemini-3.1-flash-lite',
            contents=[types.Part.from_text(text=prompt)]
        )
        
        print(f"\nAI Summary:\n{response.text}\n")

if __name__ == "__main__":
    # Specify the prompt version to test locally
    run_local_prompt_exploration("medical-summary-v4.md")

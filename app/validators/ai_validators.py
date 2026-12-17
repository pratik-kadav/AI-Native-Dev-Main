import json
import re

class MalformedAIRequestError(Exception):
    pass

def redact_pii(text):
    """
    Basic PII redaction: masks phone numbers and email addresses.
    
    Coverage:
    - Emails: Standard email formats.
    - Phones: Various formats including NNN-NNN-NNNN, NNN.NNN.NNNN, (NNN) NNN-NNNN, NNN NNN NNNN, and +1-NNN-NNN-NNNN.
    
    Limitations:
    - May over-redact sequences that match the phone number pattern (e.g., some ID numbers).
    """
    # Email: Fixed character class to [A-Za-z]
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b', '[EMAIL_REDACTED]', text)
    
    # Phone: Expanded to catch common formats
    # Matches:
    # 123-456-7890
    # 123.456.7890
    # (123) 456-7890
    # 123 456 7890
    # +1-123-456-7890
    phone_pattern = r'(\+1-)?(\b\d{3}[-\.\s]\d{3}[-\.\s]\d{4}\b|\(\d{3}\)\s\d{3}-\d{4})'
    text = re.sub(phone_pattern, '[PHONE_REDACTED]', text)
    
    return text

def validate_appointment_request(data):
    """
    Validates the structure and types of the LLM output.
    """
    if not isinstance(data, dict):
        raise MalformedAIRequestError("Response is not a JSON object")

    # Required field
    if "intent" not in data:
        raise MalformedAIRequestError("Missing required field: 'intent'")

    # Enum validation
    allowed_intents = ["BOOK", "CANCEL", "RESCHEDULE", "STATUS", "OTHER"]
    if data["intent"] not in allowed_intents:
        raise MalformedAIRequestError(f"Invalid intent: {data['intent']}")

    # Type validation for optional fields
    for field in ["appointment_id", "requested_date", "reason"]:
        if field in data and not isinstance(data[field], (str, type(None))):
             raise MalformedAIRequestError(f"Field '{field}' must be a string")

    return data


def clean_clinical_note_for_llm(raw_text, max_chars=4000):
    """
    Cleans raw Markdown clinical notes before sending to the LLM:
    1. Strips Markdown formatting syntax (headings, bold/italic, list markers).
    2. Normalizes whitespace.
    3. Redacts basic PII (emails/phones).
    4. Escapes angle brackets to prevent delimiter breakout.
    """
    if not raw_text or not str(raw_text).strip():
        raise MalformedAIRequestError("Clinical note is empty.")

    text = str(raw_text).replace('\r\n', '\n').replace('\r', '\n')
    # Strip Markdown headings and list prefixes line-by-line
    cleaned_lines = []
    for line in text.split('\n'):
        line = re.sub(r'^\s*#{1,6}\s+', '', line)
        line = re.sub(r'^\s*[-*•]\s+', '', line)
        line = re.sub(r'^\s*\d+\.\s+', '', line)
        line = re.sub(r'\*\*(.+?)\*\*', r'\1', line)
        line = re.sub(r'__(.+?)__', r'\1', line)
        line = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'\1', line)
        line = re.sub(r'\s+', ' ', line).strip()
        if line:
            cleaned_lines.append(line)

    cleaned = '\n'.join(cleaned_lines).strip()
    if not cleaned:
        raise MalformedAIRequestError("Clinical note is empty after cleaning.")

    cleaned = redact_pii(cleaned)
    cleaned = cleaned.replace('<', '&lt;').replace('>', '&gt;')
    return cleaned[:max_chars]


def validate_simplified_note(data):
    """
    Validates structured JSON output from the clinical-note simplification model.
    Enforces Ticket B3.1.1: never let unvalidated model output reach the rest of the system.
    """
    if not isinstance(data, dict):
        raise MalformedAIRequestError("Simplified note response is not a JSON object.")

    required_fields = ['plain_summary', 'key_takeaways', 'next_steps', 'terms_explained']
    for field in required_fields:
        if field not in data:
            raise MalformedAIRequestError(f"Missing required field: '{field}'")

    plain_summary = data['plain_summary']
    if not isinstance(plain_summary, str) or not plain_summary.strip():
        raise MalformedAIRequestError("Field 'plain_summary' must be a non-empty string.")

    validated = {'plain_summary': plain_summary.strip()}

    for list_field in ('key_takeaways', 'next_steps'):
        items = data[list_field]
        if not isinstance(items, list) or not all(isinstance(x, str) for x in items):
            raise MalformedAIRequestError(f"Field '{list_field}' must be a list of strings.")
        validated[list_field] = [x.strip() for x in items if x.strip()]

    terms = data['terms_explained']
    if not isinstance(terms, list):
        raise MalformedAIRequestError("Field 'terms_explained' must be a list.")

    cleaned_terms = []
    for item in terms:
        if not isinstance(item, dict):
            raise MalformedAIRequestError("Each entry in 'terms_explained' must be an object.")
        term = item.get('term')
        meaning = item.get('plain_meaning')
        if not isinstance(term, str) or not term.strip() or not isinstance(meaning, str) or not meaning.strip():
            raise MalformedAIRequestError("Each 'terms_explained' entry requires non-empty 'term' and 'plain_meaning'.")
        cleaned_terms.append({'term': term.strip(), 'plain_meaning': meaning.strip()})

    validated['terms_explained'] = cleaned_terms
    return validated


def validate_rag_answer(data, allowed_chunk_ids):
    """
    Validates structured RAG output and verifies that cited_chunk_ids
    actually belong to the retrieved top-k chunks (Tickets B3.1.1 & B3.3.3).
    """
    if not isinstance(data, dict):
        raise MalformedAIRequestError("RAG response is not a JSON object.")

    for field in ("answer", "sufficient_context", "cited_chunk_ids"):
        if field not in data:
            raise MalformedAIRequestError(f"Missing required RAG field: '{field}'")

    answer = data["answer"]
    if not isinstance(answer, str) or not answer.strip():
        raise MalformedAIRequestError("RAG 'answer' must be a non-empty string.")

    sufficient = data["sufficient_context"]
    if not isinstance(sufficient, bool):
        raise MalformedAIRequestError("RAG 'sufficient_context' must be a boolean.")

    cited = data["cited_chunk_ids"]
    if not isinstance(cited, list) or not all(isinstance(x, str) for x in cited):
        raise MalformedAIRequestError("RAG 'cited_chunk_ids' must be a list of strings.")

    allowed_set = set(allowed_chunk_ids)
    invalid_citations = [cid for cid in cited if cid not in allowed_set]
    if invalid_citations:
        raise MalformedAIRequestError(f"Model cited non-retrieved chunk IDs: {invalid_citations}")

    return {
        "answer": answer.strip(),
        "sufficient_context": sufficient,
        "cited_chunk_ids": cited if sufficient else [],
    }

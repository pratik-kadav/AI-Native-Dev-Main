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

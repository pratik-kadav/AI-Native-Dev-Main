import re
from datetime import datetime, timezone
from app.exceptions import ValidationError as DomainValidationError

class ValidationError(DomainValidationError):
    def __init__(self, errors):
        self.errors = errors
        super().__init__("Validation failed", user_message="Invalid input provided.")

class AppointmentBookingSchema:
    @staticmethod
    def validate(data):
        """
        Validates and sanitizes raw input data for appointment booking.
        Returns a sanitized dict or raises ValidationError containing a dict of field errors.
        """
        if not isinstance(data, dict):
            data = {}
        errors = {}
        
        # Required fields (middle_name is explicitly NOT required)
        required = ['first_name', 'last_name', 'dob', 'contact_info', 'start_time', 'reason_for_visit', 'practitioner_id']
        for field in required:
            if not data.get(field) or (isinstance(data.get(field), str) and not data.get(field).strip()):
                errors[field] = "This field is required."

        # Name validation (alphanumeric only)
        name_pattern = r"^[a-zA-Z\s\-']+$"
        for field in ['first_name', 'last_name', 'middle_name']:
            if data.get(field) and not re.match(name_pattern, data.get(field)):
                errors[field] = "Name must only contain alphabetic characters, spaces, hyphens, or apostrophes."

        # Concatenate name (handle optional middle_name correctly)
        first = data.get('first_name', '').strip()
        middle = data.get('middle_name', '').strip()
        last = data.get('last_name', '').strip()

        # Build list of parts and join with space, ensures no double spaces for empty middle name
        name_parts = [part for part in [first, middle, last] if part]
        name = ' '.join(name_parts)

        
        # Email/Contact validation (regex)
        email_pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        phone_pattern = r'^\d{10}$'
        
        contact = data.get('contact_info', '')
        if contact and not (re.match(email_pattern, contact) or re.match(phone_pattern, contact)):
            errors['contact_info'] = "Contact info must be a valid email or 10-digit phone number."
            
        # Date parsing
        dob_str = data.get('dob')
        if dob_str:
            try:
                dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
            except ValueError:
                errors['dob'] = "DOB must be in YYYY-MM-DD format."
        else:
            dob = None

        # Flexible time parsing (supports ISO 8601 with offset)
        time_str = data.get('start_time')
        if time_str:
            try:
                # 1. Parse into a datetime object (support trailing 'Z' on Python < 3.11)
                normalized_time = time_str.strip()
                if normalized_time.endswith('Z'):
                    normalized_time = normalized_time[:-1] + '+00:00'
                dt = datetime.fromisoformat(normalized_time)
                
                # 2. Ensure it's offset-aware (if not, assume UTC as per project standard)
                if dt.tzinfo is None:
                    dt = dt.replace(tzinfo=timezone.utc)
                
                # 3. Convert to UTC and remove tzinfo for DB
                start_time = dt.astimezone(timezone.utc).replace(tzinfo=None)
            except ValueError:
                errors['start_time'] = "Invalid date or time format."
        else:
            start_time = None
            
        # Minimal length for clinical fields
        if len(data.get('reason_for_visit', '')) < 5:
            errors['reason_for_visit'] = "Reason for visit must be at least 5 characters."
            
        # Aggregate symptoms
        symptom_tags = data.get('symptom_tags', [])
        if isinstance(symptom_tags, str):
            symptom_tags = symptom_tags.split(',')
        
        all_symptoms = [s.strip() for s in symptom_tags if s.strip()]
        manual_symptoms = data.get('symptoms', '').strip()
        
        if manual_symptoms:
            all_symptoms.append(manual_symptoms)
        
        # Validation: either tags or manual symptoms must be provided
        if not all_symptoms:
            errors['symptoms'] = "Please provide at least one symptom, either by selecting tags or typing manually."
        
        if errors:
            raise ValidationError(errors)
        
        return {
            'name': name,
            'dob': dob,
            'contact_info': contact.strip(),
            'start_time': start_time,
            'reason_for_visit': data.get('reason_for_visit', '').strip(),
            'symptoms': ", ".join(all_symptoms)
        }

import pytest
from app.validators.appointment_forms import AppointmentBookingSchema, ValidationError
from datetime import date, datetime

def test_validator_valid_data_with_timezone_offset():
    data = {
        'first_name': 'John',
        'last_name': 'Doe',
        'dob': '1990-05-15',
        'contact_info': 'john@example.com',
        'start_time': '2026-07-20T10:00+05:30',
        'reason_for_visit': 'Routine Checkup',
        'symptoms': 'Headache',
        'practitioner_id': 1
    }
    sanitized = AppointmentBookingSchema.validate(data)
    # 10:00 IST is 04:30 UTC
    assert sanitized['start_time'] == datetime(2026, 7, 20, 4, 30)

def test_validator_valid_data_iso():
    data = {
        'first_name': 'John',
        'last_name': 'Doe',
        'dob': '1990-05-15',
        'contact_info': 'john@example.com',
        'start_time': '2026-07-20T10:00',
        'reason_for_visit': 'Routine Checkup',
        'symptoms': 'Headache',
        'practitioner_id': 1
    }
    sanitized = AppointmentBookingSchema.validate(data)
    assert sanitized['name'] == 'John Doe'
    assert sanitized['dob'] == date(1990, 5, 15)
    assert sanitized['start_time'] == datetime(2026, 7, 20, 10, 0)
    assert sanitized['symptoms'] == 'Headache'

def test_validator_valid_data_with_tags():
    data = {
        'first_name': 'Jane',
        'last_name': 'Smith',
        'dob': '1985-08-22',
        'contact_info': '1234567890',
        'start_time': '2026-07-21T10:30',
        'reason_for_visit': 'Follow up',
        'symptom_tags': 'Fever, Cough',
        'practitioner_id': 1
    }
    sanitized = AppointmentBookingSchema.validate(data)
    assert sanitized['symptoms'] == 'Fever, Cough'

def test_validator_invalid_contact():
    data = {
        'first_name': 'John',
        'last_name': 'Doe',
        'dob': '1990-05-15',
        'contact_info': 'invalid-contact',
        'start_time': '2026-07-20T10:00',
        'reason_for_visit': 'Routine Checkup',
        'symptoms': 'Headache'
    }
    with pytest.raises(ValidationError) as excinfo:
        AppointmentBookingSchema.validate(data)
    assert 'contact_info' in excinfo.value.errors

def test_validator_missing_fields():
    data = {'first_name': 'John'}
    with pytest.raises(ValidationError) as excinfo:
        AppointmentBookingSchema.validate(data)
    assert 'last_name' in excinfo.value.errors
    assert 'dob' in excinfo.value.errors

import pytest
from datetime import date
from app.validators.appointment_forms import AppointmentBookingSchema
from app.services.patient_service import PatientService
from app.services.appointment_service import AppointmentStateService
from app.models import Patient, db
from app import create_app
from app.config import Config
from cryptography.fernet import Fernet

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SECRET_KEY = 'test'
    PHI_ENCRYPTION_KEY = Fernet.generate_key().decode()

@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        # Force table creation in memory
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

def test_validator_name_concatenation_optional_middle_name():
    # Test with middle name
    data_with_middle = {
        'first_name': 'John',
        'middle_name': 'Q',
        'last_name': 'Doe',
        'dob': '1990-05-15',
        'contact_info': 'john@example.com',
        'start_time': '2026-07-20T10:00',
        'reason_for_visit': 'Routine Checkup',
        'symptoms': 'Headache',
        'practitioner_id': 1
    }
    sanitized = AppointmentBookingSchema.validate(data_with_middle)
    assert sanitized['name'] == 'John Q Doe'

    # Test without middle name
    data_no_middle = {
        'first_name': 'John',
        'last_name': 'Doe',
        'dob': '1990-05-15',
        'contact_info': 'john@example.com',
        'start_time': '2026-07-20T10:00',
        'reason_for_visit': 'Routine Checkup',
        'symptoms': 'Headache',
        'practitioner_id': 1
    }
    sanitized = AppointmentBookingSchema.validate(data_no_middle)
    assert sanitized['name'] == 'John Doe'

def test_get_or_create_patient_no_duplicate_without_middle_name(app):
    with app.app_context():
        # Setup: Data with empty middle name
        # Use date object for DOB
        dob_date = date(1990, 5, 15)
        
        # Test: Ensure validation produces 'John Doe' (no double spaces)
        sanitized = AppointmentBookingSchema.validate({
            'first_name': 'John',
            'middle_name': '',
            'last_name': 'Doe',
            'dob': '1990-05-15',
            'contact_info': 'john@example.com',
            'start_time': '2026-07-20T10:00',
            'reason_for_visit': 'Routine Checkup',
            'symptoms': 'Headache',
            'practitioner_id': 1
        })
        assert sanitized['name'] == 'John Doe'

        # Test: Duplicate creation prevention
        name = "John Doe"
        contact = "john@example.com"

        # Book twice
        pid1 = PatientService.get_or_create_patient(name, dob_date, contact)
        pid2 = PatientService.get_or_create_patient(name, dob_date, contact)

        assert pid1 == pid2

        # Assert only one patient record
        patients = Patient.query.filter_by(name=name, dob=dob_date).all()
        assert len(patients) == 1

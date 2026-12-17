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
    RATELIMIT_ENABLED = False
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


def test_validator_accepts_utc_z_suffix():
    """Verify AppointmentBookingSchema accepts JS toISOString() UTC 'Z' timestamps on Python 3.10."""
    sanitized = AppointmentBookingSchema.validate({
        'first_name': 'Jane',
        'last_name': 'Doe',
        'dob': '1992-03-10',
        'contact_info': 'jane@example.com',
        'start_time': '2026-12-20T10:00:00.000Z',
        'reason_for_visit': 'Routine Checkup',
        'symptom_tags': ['Fever'],
        'practitioner_id': 1,
    })
    assert sanitized['start_time'].year == 2026
    assert sanitized['start_time'].tzinfo is None


def test_api_book_utc_z_and_field_errors(app):
    """Verify /api/book accepts UTC 'Z' timestamps and returns per-field errors on invalid input."""
    from app.models import Practitioner, ClinicRoom, User

    with app.app_context():
        doc_user = User(username="dr_reg", role="PRACTITIONER")
        doc_user.set_password("pass")
        db.session.add(doc_user)
        db.session.flush()
        doc = Practitioner(user_id=doc_user.id, name="Dr. Reg", department="General")
        room = ClinicRoom(name="Room Reg", department="General", is_operational=True)
        db.session.add_all([doc, room])
        db.session.commit()
        doc_id = doc.id

    client = app.test_client()

    # 1. Valid booking with JS toISOString() 'Z' timestamp succeeds
    res_ok = client.post('/api/book', json={
        'practitioner_id': str(doc_id),
        'first_name': 'Jane',
        'middle_name': '',
        'last_name': 'Doe',
        'dob': '1992-03-10',
        'contact_info': 'jane@example.com',
        'start_time': '2026-12-20T10:00:00.000Z',
        'reason_for_visit': 'Annual checkup',
        'symptom_tags': ['Fever'],
        'symptoms': '',
    })
    assert res_ok.status_code == 200
    assert res_ok.get_json()['status'] == 'success'
    assert res_ok.get_json()['token']

    # 2. Invalid start_time returns 400 with field-level 'errors' preserved
    res_bad = client.post('/api/book', json={
        'practitioner_id': str(doc_id),
        'first_name': 'Jane',
        'last_name': 'Doe',
        'dob': '1992-03-10',
        'contact_info': 'jane@example.com',
        'start_time': 'not-a-date',
        'reason_for_visit': 'Annual checkup',
        'symptom_tags': ['Fever'],
    })
    assert res_bad.status_code == 400
    bad_json = res_bad.get_json()
    assert 'errors' in bad_json
    assert 'start_time' in bad_json['errors']

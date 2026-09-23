import pytest
from app import create_app, db
from app.models import Patient
from app.services.patient_service import PatientService
from app.services.appointment_service import AppointmentStateService
from app.config import Config
from app.validators.appointment_forms import AppointmentBookingSchema
from cryptography.fernet import Fernet
import os

from datetime import date
# Ensure we don't hit validation errors in Config
os.environ['FLASK_SECRET_KEY'] = 'test-key'
os.environ['PHI_ENCRYPTION_KEY'] = Fernet.generate_key().decode()

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

def test_patient_creation_isolated(app):
    with app.app_context():
        # Setup: Data
        name = "John Doe"
        dob = date(1990, 5, 15)
        contact = "john@example.com"

        # Create
        pid = PatientService.get_or_create_patient(name, dob, contact)
        
        # Assert
        patient = Patient.query.get(pid)
        assert patient.name == name
        assert len(Patient.query.all()) == 1

def test_get_or_create_patient_duplicate_prevention(app):
    with app.app_context():
        # Duplicate patient test
        name = "John Doe"
        dob = date(1990, 5, 15)
        contact = "john@example.com"
        
        pid1 = PatientService.get_or_create_patient(name, dob, contact)
        pid2 = PatientService.get_or_create_patient(name, dob, contact)
        
        assert pid1 == pid2
        assert Patient.query.count() == 1

def test_booking_no_middle_name(app):
    with app.app_context():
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

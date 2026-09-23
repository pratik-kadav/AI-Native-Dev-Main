import pytest
from datetime import datetime, timedelta
from app import create_app, db
from app.models import db, User, Practitioner, Patient, Appointment, ClinicRoom
from app.config import Config
from app.services.appointment_service import AppointmentStateService
from cryptography.fernet import Fernet

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    PHI_ENCRYPTION_KEY = Fernet.generate_key().decode()

@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        # Seed minimal data
        doctor_user = User(username="dr_test", role="PRACTITIONER")
        doctor_user.set_password("pass")
        db.session.add(doctor_user)
        db.session.commit()
        
        dr = Practitioner(user_id=doctor_user.id, name="Dr. Test", department="Cardiology")
        db.session.add(dr)
        
        room = ClinicRoom(name="Exam Room 1", department="Cardiology", is_operational=True)
        db.session.add(room)
        db.session.commit()
        
        yield app
        db.drop_all()

def test_receptionist_booking_sets_scheduled(app):
    """Receptionist should have atomic bypass and get SCHEDULED status."""
    with app.app_context():
        # Setup receptionist
        receptionist = User(username='recept_test', role='CLINIC_RECEPTIONIST')
        receptionist.set_password("pass")
        db.session.add(receptionist)
        db.session.commit()
        
        patient = Patient(name='P1', dob=datetime(1990, 1, 1), contact_info='a@b.com')
        # Use existing practitioner from app fixture (ID 1)
        practitioner = Practitioner.query.get(1)
        db.session.add(patient)
        db.session.commit()
        
        start = datetime.utcnow() + timedelta(days=2)
        end = start + timedelta(minutes=30)
        
        apt_dto = AppointmentStateService.book_appointment(patient.id, practitioner.id, start, end, 'Reason', 'Symptoms', user=receptionist)
        apt = Appointment.query.get(apt_dto['id'])
        
        assert apt.status == 'SCHEDULED'
        assert apt.actor_id == receptionist.id

def test_practitioner_booking_sets_pending(app):
    """Practitioner should be routed to triage (PENDING_VERIFICATION)."""
    with app.app_context():
        # Get existing practitioner user (from app fixture)
        dr = User.query.filter_by(username='dr_test').first()
        
        patient = Patient(name='P2', dob=datetime(1990, 1, 1), contact_info='c@d.com')
        # Use existing practitioner from app fixture (ID 1)
        practitioner = Practitioner.query.get(1)
        db.session.add(patient)
        db.session.commit()
        
        start = datetime.utcnow() + timedelta(days=3)
        end = start + timedelta(minutes=30)
        
        apt_dto = AppointmentStateService.book_appointment(patient.id, practitioner.id, start, end, 'Reason', 'Symptoms', user=dr)
        apt = Appointment.query.get(apt_dto['id'])
        
        assert apt.status == 'PENDING_VERIFICATION'
        assert apt.actor_id == dr.id

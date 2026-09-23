import pytest
from app import create_app, db
from app.models import Patient, Practitioner, AuditLog, ClinicRoom
from app.services.appointment_service import AppointmentStateService
from app.config import Config
from datetime import datetime, timedelta

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        # Seed minimal data
        practitioner = Practitioner(name="Dr. Smith", department="Cardiology")
        patient = Patient(name="Test Patient", dob=datetime(1990, 1, 1).date(), contact_info="test@test.com")
        room = ClinicRoom(name="Exam Room 1", department="Cardiology", is_operational=True)
        db.session.add_all([practitioner, patient, room])
        db.session.commit()
        yield app
        db.drop_all()

def test_book_appointment_audit_log_on_failure(app):
    with app.app_context():
        # Setup: Retrieve seeded data
        patient = Patient.query.first()
        practitioner = Practitioner.query.first()

        # 1. Create a successful appointment (double-booking setup)
        start_time = datetime.utcnow() + timedelta(days=1)
        end_time = start_time + timedelta(minutes=30)
        
        AppointmentStateService.book_appointment(patient.id, practitioner.id, start_time, end_time, "Test", "Test")
        
        # 2. Attempt to create a second appointment (inducing double-booking)
        from app.exceptions import BookingConflictError
        with pytest.raises(BookingConflictError):
            AppointmentStateService.book_appointment(patient.id, practitioner.id, start_time, end_time, "Test", "Test")
        
        # 3. Verify audit log contains APPOINTMENT_FAILED
        failed_log = AuditLog.query.filter_by(action="APPOINTMENT_FAILED").first()
        assert failed_log is not None
        assert "Booking failed for Patient" in failed_log.details

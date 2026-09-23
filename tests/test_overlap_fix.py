
import pytest
from datetime import datetime, timedelta, timezone
from app import create_app, db
from app.models import Patient, Practitioner, Appointment, ClinicRoom
from app.services.appointment_service import AppointmentStateService
from app.exceptions import BookingConflictError
from app.config import Config

class OverlapTestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

@pytest.fixture
def app():
    app = create_app(OverlapTestConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()

def test_overlap_protection(app):
    with app.app_context():
        # Setup data
        p1 = Patient(name="Patient One", dob=datetime(1990, 1, 1).date(), contact_info="123")
        p2 = Patient(name="Patient Two", dob=datetime(1990, 1, 1).date(), contact_info="456")
        practitionerA = Practitioner(name="Dr. Smith", department="General")
        practitionerB = Practitioner(name="Dr. Jones", department="General")
        room1 = ClinicRoom(name="Room 1", department="General")
        db.session.add_all([p1, p2, practitionerA, practitionerB, room1])
        db.session.commit()

        start = datetime.now(timezone.utc) + timedelta(days=1)
        end = start + timedelta(hours=1)

        # Book first appointment for p1 with practitionerA
        AppointmentStateService.book_appointment(p1.id, practitionerA.id, start, end, "Reason", "Symptoms")

        # 1. Test Patient overlap (same patient, different slot)
        with pytest.raises(BookingConflictError, match="Patient has an overlapping active appointment."):
            AppointmentStateService.book_appointment(p1.id, practitionerA.id, start + timedelta(minutes=30), end + timedelta(minutes=30), "Reason", "Symptoms")

        # 2. Test Practitioner overlap (different patient, same slot)
        with pytest.raises(BookingConflictError, match="Practitioner is double-booked."):
            AppointmentStateService.book_appointment(p2.id, practitionerA.id, start + timedelta(minutes=15), end - timedelta(minutes=15), "Reason", "Symptoms")

        # 3. Test Patient overlap (same patient, different practitioner, same slot)
        with pytest.raises(BookingConflictError, match="Patient has an overlapping active appointment."):
            AppointmentStateService.book_appointment(p1.id, practitionerB.id, start + timedelta(minutes=15), end - timedelta(minutes=15), "Reason", "Symptoms")

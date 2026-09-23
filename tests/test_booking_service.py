import pytest
from datetime import datetime, timedelta
from app import create_app, db
from app.models import Patient, Practitioner, ClinicRoom, Appointment
from app.services.booking_service import BookingService
from app.exceptions import BookingConflictError
from app.config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'

@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        # Seed minimal data
        dr = Practitioner(name="Dr. Test", department="Cardiology", user_id=1)
        room = ClinicRoom(name="Room A", department="Cardiology", is_operational=True)
        patient = Patient(name="Test Patient", dob=datetime(1990, 1, 1).date(), contact_info="test@test.com")
        db.session.add_all([dr, room, patient])
        db.session.commit()
        yield app
        db.drop_all()

def test_book_appointment_success(app):
    with app.app_context():
        start = datetime.utcnow() + timedelta(days=1)
        end = start + timedelta(hours=1)
        
        apt = BookingService.book_appointment(
            patient_id=1,
            practitioner_id=1,
            start_time=start,
            end_time=end,
            reason_for_visit="Test",
            symptoms="Pain"
        )
        assert apt is not None
        assert apt.status == 'PENDING_VERIFICATION'
        assert Appointment.query.count() == 1

def test_book_appointment_conflict(app):
    with app.app_context():
        start = datetime.utcnow() + timedelta(days=1)
        end = start + timedelta(hours=1)
        
        # Book first
        BookingService.book_appointment(1, 1, start, end, "Reason", "Symptoms")
        
        # Book second (conflict)
        with pytest.raises(BookingConflictError):
            BookingService.book_appointment(1, 1, start, end, "Reason", "Symptoms")

def test_get_available_room(app):
    with app.app_context():
        start = datetime.utcnow() + timedelta(days=1)
        end = start + timedelta(hours=1)
        
        # Room should be available
        room = BookingService.get_available_room("Cardiology", start, end)
        assert room is not None
        assert room.name == "Room A"
        
        # Book the room
        BookingService.book_appointment(1, 1, start, end, "Reason", "Symptoms")
        
        # Room should now be unavailable
        room = BookingService.get_available_room("Cardiology", start, end)
        assert room is None

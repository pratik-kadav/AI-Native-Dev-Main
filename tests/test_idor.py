import pytest
from datetime import datetime, timedelta
from app.models import Appointment, Patient, Practitioner, User
from app import db
from app.services.appointment_service import AppointmentStateService
from app.exceptions import ForbiddenError

def test_idor_unauthorized_authenticated_user(app):
    """Verify authenticated user cannot access appointment they do not own."""
    with app.app_context():
        # Setup: Create patient, practitioner, and appointment
        patient = Patient(name="Owner Patient", dob=datetime(1990, 1, 1).date(), contact_info="owner@example.com")
        db.session.add(patient)
        db.session.commit()
        
        practitioner = Practitioner.query.filter_by(name="Dr. Test").first()
        
        appointment = Appointment(
            patient_id=patient.id,
            practitioner_id=practitioner.id,
            status='SCHEDULED',
            start_time=datetime.now(),
            end_time=datetime.now() + timedelta(hours=1),
            secure_token="unique-token"
        )
        db.session.add(appointment)
        db.session.commit()
        apt_id = str(appointment.id)
        
        # Unauthorized user (different patient)
        unauthorized_patient = Patient(name="Other Patient", dob=datetime(1995, 1, 1).date(), contact_info="other@example.com")
        db.session.add(unauthorized_patient)
        db.session.commit()
        unauthorized_user = User(id=unauthorized_patient.id, username="other_user", role="PATIENT")
        
        # Act & Assert
        with pytest.raises(ForbiddenError):
            AppointmentStateService.get_appointment_by_id(apt_id=apt_id, user=unauthorized_user)

import pytest
from app.models import Appointment
from app.services.appointment_service import AppointmentStateService

def test_phi_exposure_minimal_dto():
    """Verify DTO masks sensitive PHI fields for non-practitioner roles."""
    
    class MockPatient:
        name = "Test Patient"
    
    class MockActor:
        role = "ADMIN"

    class MockAppointment:
        id = 1
        patient_id = 1
        practitioner_id = 1
        room_id = 1
        start_time = "2026-08-08 10:00"
        end_time = "2026-08-08 10:30"
        status = "SCHEDULED"
        secure_token = "token123"
        reason_for_visit = "Secret Reason"
        symptoms = "Secret Symptoms"
        clinical_notes = "Secret Notes"
        patient = MockPatient()
        practitioner = None
        room = None
        actor = MockActor()
        
    apt = MockAppointment()
    
    # Test minimal DTO (non-practitioner role)
    masked_dto = AppointmentStateService._to_dto(apt, viewer_role='ADMIN')
    
    assert 'reason_for_visit' not in masked_dto
    assert 'symptoms' not in masked_dto
    assert 'clinical_notes' not in masked_dto
    
    # Test full DTO (practitioner role)
    full_dto = AppointmentStateService._to_dto(apt, viewer_role='PRACTITIONER')
    
    assert full_dto['reason_for_visit'] == "Secret Reason"
    assert full_dto['symptoms'] == "Secret Symptoms"
    assert full_dto['clinical_notes'] == "Secret Notes"

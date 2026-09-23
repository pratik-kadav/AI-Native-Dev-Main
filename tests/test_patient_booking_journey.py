import pytest
from datetime import datetime, timedelta
from app.models import Appointment, Patient
from app import db
from tests.utils import is_postgresql

def test_stateless_patient_booking_flow(client, app):
    if not is_postgresql():
        pytest.skip("SQLite memory lock limitations prevent atomic triage state transitions")

    with app.app_context():
        from app.models import Practitioner
        practitioner = Practitioner.query.first()
        practitioner_id = practitioner.id
    
    booking_data = {
        "first_name": "John",
        "last_name": "Doe",
        "dob": "1990-01-01",
        "contact_info": "john@example.com",
        "start_time": (datetime.now() + timedelta(days=2)).isoformat(),
        "reason_for_visit": "Consultation for symptoms",
        "symptoms": "Headache",
        "practitioner_id": practitioner_id
    }
    
    response = client.post(f'/api/book?practitioner_id={practitioner_id}', json=booking_data)
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'success'
    token = data['token']
    assert token is not None

    with app.app_context():
        apt = Appointment.query.filter_by(secure_token=token).first()
        assert apt is not None
        assert apt.status == 'PENDING_VERIFICATION'
        
        patient = Patient.query.filter_by(name="John Doe").first()
        assert patient is not None
        assert patient.contact_info == "john@example.com"

    response = client.get(f'/confirmation/{token}')
    assert response.status_code == 200
    assert b"Booking Confirmed" in response.data

    # 4. Simulate a triage action (Accept reschedule)
    with app.app_context():
        apt = Appointment.query.filter_by(secure_token=token).first()
        apt.status = 'PROPOSED_RESCHEDULE'
        db.session.commit()
        # Explicitly remove the session to force a fresh reload in the next context
        db.session.remove()

    # Pass BOTH the token and the action parameters inside the unified JSON body payload
    triage_data = {
        "token": token,
        "accept": True
    }
    response = client.post('/api/v1/appointments/proposal-response', json=triage_data)
    
    assert response.status_code == 200
    assert response.get_json()['message'] == "Response processed"

def test_require_token_middleware_interception(client):
    response = client.get('/confirmation/invalid_token', follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == '/'

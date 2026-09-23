import pytest
from datetime import datetime, timedelta
from app.models import Appointment, ClinicRoom, Patient
from app import db
from app.utils import generate_secure_token

def test_staff_login_and_access(client):
    """Verify staff can login and access authorized dashboard."""
    # 1. Login
    response = client.post('/auth/login', data={
        "username": "admin_test",
        "password": "pass"
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b"Dashboard" in response.data

    # 2. Access Reception Dashboard
    response = client.get('/staff/reception')
    assert response.status_code == 200
    assert b"Appointment Requests" in response.data

def test_practitioner_view_chart(client, app):
    """Verify practitioners can access their appointment charts."""
    # Pre-condition: Need an appointment to view
    with app.app_context():
        # Setup data
        from app.models import Appointment, Patient, Practitioner
        p = Patient(name="Test Patient", dob=datetime(1990, 1, 1).date(), contact_info="test@example.com")
        db.session.add(p)
        db.session.commit()
        
        dr = Practitioner.query.filter_by(name="Dr. Test").first()
        
        apt = Appointment(
            patient_id=p.id,
            practitioner_id=dr.id,
            status='SCHEDULED',
            start_time=datetime.now() + timedelta(hours=1),
            end_time=datetime.now() + timedelta(hours=1, minutes=30),
            secure_token=generate_secure_token()
        )
        db.session.add(apt)
        db.session.commit()
        apt_id = apt.id
    
    # 1. Login as Practitioner
    client.post('/auth/login', data={"username": "dr_test", "password": "pass"})
    
    # 2. Access Chart
    response = client.get(f'/staff/doctor/charts/{apt_id}')
    assert response.status_code == 200
    assert b"Chart" in response.data

def test_unauthorized_role_access(client):
    """Verify practitioners cannot access reception dashboards."""
    # 1. Login as Practitioner
    client.post('/auth/login', data={
        "username": "dr_test",
        "password": "pass"
    })
    
    # 2. Try to access Admin/Reception route
    response = client.get('/staff/reception', follow_redirects=True)
    assert response.status_code == 403

def test_staff_checkin_flow(client, app):
    """Verify staff can check-in an existing appointment."""
    # Pre-condition: Need an appointment to check-in
    with app.app_context():
        # Create a patient
        p = Patient(name="Test Patient", dob=datetime(1990, 1, 1).date(), contact_info="test@example.com")
        db.session.add(p)
        db.session.commit()

        # Get practitioner and room
        from app.models import Practitioner, ClinicRoom
        dr = Practitioner.query.filter_by(name="Dr. Test").first()
        room = ClinicRoom.query.filter_by(name="Test Room 1").first()
        room_id = room.id
        
        # Using the dr_test practitioner
        apt = Appointment(
            patient_id=p.id,
            practitioner_id=dr.id,
            status='SCHEDULED',
            start_time=datetime.now() + timedelta(hours=1),
            end_time=datetime.now() + timedelta(hours=1, minutes=30),
            secure_token=generate_secure_token()
        )
        db.session.add(apt)
        db.session.commit()
        apt_id = apt.id

    # 1. Login
    client.post('/auth/login', data={"username": "admin_test", "password": "pass"})
    
    # 2. Check-in
    response = client.post(f'/staff/reception/checkin/{apt_id}', data={
        "room_id": room_id
    })
    
    assert response.status_code == 302 # Redirects to dashboard
    with app.app_context():
        apt = Appointment.query.get(apt_id)
        assert apt.status == 'CHECKED_IN'
        assert apt.room_id == room_id

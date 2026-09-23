import pytest
import threading
import queue
from datetime import datetime, timedelta
from unittest.mock import patch
from app.models import Appointment, Patient, Practitioner, ClinicRoom, User
from app import db
from app.services import AppointmentStateService
from app.utils import generate_secure_token
from tests.utils import is_postgresql

def checkin_worker(app, apt_id, room_id, user_id, results_queue):
    with app.app_context():
        # Patch audit log within the worker thread
        with patch('app.services.appointment_service._create_audit_log'):
            try:
                # Use a specific user_id as required by the service
                res = AppointmentStateService.checkin_appointment(apt_id, room_id, user_id=user_id)
                results_queue.put(('success', res))
            except Exception as e:
                results_queue.put(('error', str(e)))

def test_concurrent_checkin_race(app):
    """Verify that concurrent check-in attempts on the same appointment do not corrupt state."""
    if not is_postgresql():
        pytest.skip("Concurrency tests require PostgreSQL")
        
    # 1. Setup appointment
    with app.app_context():
        # Create a patient
        p = Patient(name="Test Patient", dob=datetime(1990, 1, 1).date(), contact_info="test@example.com")
        db.session.add(p)
        db.session.commit()
        
        dr = Practitioner.query.first()
        rooms = ClinicRoom.query.all()
        admin = User.query.filter_by(role='CLINIC_ADMINISTRATOR').first()
        
        assert len(rooms) >= 2, "Need at least 2 rooms for race condition test"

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
        room1_id = rooms[0].id
        room2_id = rooms[1].id
        user_id = admin.id

    # 2. Run workers
    results_queue = queue.Queue()
    t1 = threading.Thread(target=checkin_worker, args=(app, apt_id, room1_id, user_id, results_queue))
    t2 = threading.Thread(target=checkin_worker, args=(app, apt_id, room2_id, user_id, results_queue))
    
    t1.start()
    t2.start()
    t1.join()
    t2.join()
    
    # 3. Assert one success, one failure
    results = []
    while not results_queue.empty():
        results.append(results_queue.get())
    
    assert len(results) == 2
    
    successes = [r for r in results if r[0] == 'success']
    errors = [r for r in results if r[0] == 'error']
    
    # One succeeds, one should fail (either ConflictError or locked error)
    assert len(successes) == 1
    assert len(errors) == 1
    
    # Verify the error was related to state or locking
    assert any(x in errors[0][1] for x in ['Conflict', 'Database error', 'Invalid status']), f"Unexpected error: {errors[0][1]}"

import os
import json
from datetime import datetime, timedelta
from app.services.ai_service import AIService
from app import create_app, db
from app.models import Appointment, Patient, Practitioner, ClinicRoom, User

# NOTE: This smoke test requires GEMINI_API_KEY to be set in your environment
# Usage: export GEMINI_API_KEY='your-key' && PYTHONPATH=. ./venv/bin/python scripts/smoke_test.py

def json_serial(obj):
    if isinstance(obj, (datetime,)):
        return obj.isoformat()
    raise TypeError ("Type %s not serializable" % type(obj))

def run_smoke_test():
    if not os.environ.get("GEMINI_API_KEY"):
        print("!!! Error: GEMINI_API_KEY environment variable not set.")
        return

    app = create_app()
    with app.app_context():
        # 1. SETUP: Create test data
        print("Setting up test data...")
        patient = Patient(name="Test Patient", dob="1990-01-01", contact_info="test@example.com")
        practitioner = Practitioner(name="Test Doctor", department="General")
        room = ClinicRoom(name="Test Room", department="General", is_operational=True)
        # Create a valid user in DB
        admin_user = User.query.filter_by(username="admin_test").first()
        if not admin_user:
            admin_user = User(username="admin_test", role='CLINIC_ADMINISTRATOR', password_hash="dummy")
            db.session.add(admin_user)
        
        db.session.add_all([patient, practitioner, room])
        db.session.commit()

        start = datetime.utcnow() + timedelta(days=1)
        end = start + timedelta(minutes=30)
        
        apt = Appointment(
            patient_id=patient.id,
            practitioner_id=practitioner.id,
            room_id=room.id,
            start_time=start,
            end_time=end,
            status="SCHEDULED",
            secure_token="test_token"
        )
        db.session.add(apt)
        db.session.commit()
        
        apt_id = apt.id
        print(f"Created test appointment with ID: {apt_id}")

        # 2. TEST: AI Service functionalities
        print("-" * 30)
        print("SMOKE TEST START - AI SERVICE E2E")
        print("-" * 30)

        # A. Tool Verification: Cancel Appointment
        try:
            test_input = f"I won't make my visit {apt_id} tomorrow. Please void it."
            print(f"\n[TEST] Cancel: '{test_input}'")
            # PASS admin_user
            response = AIService.classify_and_extract(test_input, user=admin_user, patient_token=apt.secure_token)
            print(f"RESPONSE: {json.dumps(response, default=json_serial)}")
            db.session.refresh(apt)
            assert apt.status == 'CANCELLED', f"Appointment status in DB should be 'CANCELLED', but got {apt.status}"
            print("PASS: Cancel appointment tool executed successfully.")
        except Exception as e:
            print(f"FAIL: Cancel appointment tool failed: {e}")

        # B. Tool Verification: Get Status
        try:
            test_input = f"What is the status of my appointment {apt_id}?"
            print(f"\n[TEST] Status: '{test_input}'")
            # PASS admin_user
            response = AIService.classify_and_extract(test_input, user=admin_user)
            print(f"RESPONSE: {json.dumps(response, default=json_serial)}")
            # The tool returns the full appointment object
            assert response.get("status") == "CANCELLED", f"Response status should be 'CANCELLED', but got {response.get('status')}"
            print("PASS: Get status tool executed successfully.")
        except Exception as e:
            print(f"FAIL: Get status tool failed: {e}")

        # C. Fallback Verification: Simple string (OTHER intent)
        try:
            test_input = "Hello there!"
            print(f"\n[TEST] Simple string: '{test_input}'")
            response = AIService.classify_and_extract(test_input)
            print(f"RESPONSE: {json.dumps(response, default=json_serial)}")
            assert response.get("intent") == "OTHER", "Intent should be 'OTHER'"
            print("PASS: Simple string intent classification (fallback) executed successfully.")
        except Exception as e:
            print(f"FAIL: Simple string classification failed: {e}")

        print("-" * 30)
        print("SMOKE TEST COMPLETE")
        print("-" * 30)

        # 3. Cleanup
        db.session.delete(apt)
        db.session.delete(patient)
        db.session.delete(practitioner)
        db.session.delete(room)
        # We do not delete admin_user because it's referenced by audit logs (RESTRICT constraint)
        db.session.commit()

if __name__ == "__main__":
    run_smoke_test()

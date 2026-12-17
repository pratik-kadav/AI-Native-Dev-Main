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
    assert full_dto['has_clinical_notes'] is True

    # Test receptionist DTO (complaint & symptoms visible, clinical_notes redacted to boolean)
    rec_dto = AppointmentStateService._to_dto(apt, viewer_role='CLINIC_RECEPTIONIST')
    assert rec_dto['reason_for_visit'] == "Secret Reason"
    assert rec_dto['symptoms'] == "Secret Symptoms"
    assert 'clinical_notes' not in rec_dto
    assert rec_dto['has_clinical_notes'] is True

    apt.clinical_notes = ""
    rec_empty_dto = AppointmentStateService._to_dto(apt, viewer_role='CLINIC_RECEPTIONIST')
    assert rec_empty_dto['has_clinical_notes'] is False


def test_clinical_notes_patient_and_receptionist_visibility(app, client):
    """Verify clinical notes storage/editing, patient visibility, and receptionist redaction."""
    from datetime import datetime, timedelta, timezone
    from app import db
    from app.models import Patient, Practitioner, ClinicRoom, User

    with app.app_context():
        rec_user = User(username="rec_phi", role="CLINIC_RECEPTIONIST")
        rec_user.set_password("pass")
        db.session.add(rec_user)

        doc = Practitioner.query.first()
        room = ClinicRoom.query.first()
        patient = Patient(name="Alice Note", dob=datetime(1990, 1, 1).date(), contact_info="alice@example.com")
        db.session.add(patient)
        db.session.flush()

        now = datetime.now(timezone.utc).replace(tzinfo=None)
        apt = Appointment(
            patient_id=patient.id,
            practitioner_id=doc.id,
            room_id=room.id,
            start_time=now + timedelta(hours=1),
            end_time=now + timedelta(hours=1, minutes=30),
            status='CHECKED_IN',
            secure_token='patient-note-token-123',
        )
        apt.reason_for_visit = "Persistent cough"
        apt.symptoms = "Cough, Fever"
        db.session.add(apt)
        db.session.commit()
        apt_id = apt.id
        token = apt.secure_token

    # 1. Before notes: patient sees placeholder; receptionist sees "no clinical notes found"
    res_pat_empty = client.get(f'/appointments/view/{token}')
    assert res_pat_empty.status_code == 200
    assert b"No clinical notes recorded yet." in res_pat_empty.data

    client.post('/auth/login', data={'username': 'rec_phi', 'password': 'pass'})
    res_rec_empty = client.get('/staff/reception')
    assert res_rec_empty.status_code == 200
    assert b"Persistent cough" in res_rec_empty.data
    assert b"Cough, Fever" in res_rec_empty.data
    assert b"no clinical notes found" in res_rec_empty.data

    res_chart_empty = client.get(f'/staff/doctor/charts/{apt_id}')
    assert res_chart_empty.status_code == 200
    assert b"Persistent cough" in res_chart_empty.data
    assert b"Cough, Fever" in res_chart_empty.data
    assert b"no clinical notes found" in res_chart_empty.data

    # 2. Practitioner saves clinical notes (CHECKED_IN -> COMPLETED) and updates them (COMPLETED)
    client.get('/auth/logout')
    client.post('/auth/login', data={'username': 'dr_test', 'password': 'pass'})
    res_save = client.post(
        f'/staff/doctor/charts/{apt_id}',
        data={'clinical_notes': 'Prescribed rest and fluids.'},
        follow_redirects=False,
    )
    assert res_save.status_code == 302

    res_update = client.post(
        f'/staff/doctor/charts/{apt_id}',
        data={'clinical_notes': 'Prescribed rest, fluids, and follow-up in 5 days.'},
        follow_redirects=False,
    )
    assert res_update.status_code == 302

    # 3. After notes: patient sees the updated clinical notes
    res_pat_filled = client.get(f'/appointments/view/{token}')
    assert res_pat_filled.status_code == 200
    assert b"Prescribed rest, fluids, and follow-up in 5 days." in res_pat_filled.data

    # 4. Receptionist sees redacted message and NEVER the actual clinical note text
    client.get('/auth/logout')
    client.post('/auth/login', data={'username': 'rec_phi', 'password': 'pass'})

    res_rec_filled = client.get('/staff/reception')
    assert res_rec_filled.status_code == 200
    assert b"clinical note found, redacted for patient privacy" in res_rec_filled.data
    assert b"Prescribed rest, fluids" not in res_rec_filled.data

    res_chart_filled = client.get(f'/staff/doctor/charts/{apt_id}')
    assert res_chart_filled.status_code == 200
    assert b"clinical note found, redacted for patient privacy" in res_chart_filled.data
    assert b"Prescribed rest, fluids" not in res_chart_filled.data


def test_clinical_notes_markdown_rendering_and_xss_safety(app, client):
    """Verify Markdown formatting renders safely to HTML and raw HTML/XSS is escaped."""
    from datetime import datetime, timedelta, timezone
    from app import db
    from app.models import Patient, Practitioner, ClinicRoom
    from app.utils import render_clinical_notes_html

    sample_md = (
        "## Assessment\n"
        "Patient has **mild fever** and *fatigue*.\n\n"
        "- Drink **plenty** of fluids\n"
        "- Rest for 48 hours\n\n"
        "1. Take ibuprofen as directed\n"
        "<script>alert('xss')</script>"
    )
    rendered = str(render_clinical_notes_html(sample_md))
    assert '<h3 class="cn-h2">Assessment</h3>' in rendered
    assert '<strong>mild fever</strong>' in rendered
    assert '<em>fatigue</em>' in rendered
    assert '<ul class="cn-ul">' in rendered
    assert '<ol class="cn-ol">' in rendered
    assert '<script>' not in rendered
    assert '&lt;script&gt;' in rendered

    with app.app_context():
        doc = Practitioner.query.first()
        room = ClinicRoom.query.first()
        patient = Patient(name="Bob Format", dob=datetime(1988, 4, 2).date(), contact_info="bob@example.com")
        db.session.add(patient)
        db.session.flush()
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        apt = Appointment(
            patient_id=patient.id,
            practitioner_id=doc.id,
            room_id=room.id,
            start_time=now + timedelta(hours=2),
            end_time=now + timedelta(hours=2, minutes=30),
            status='COMPLETED',
            secure_token='format-token-456',
        )
        apt.reason_for_visit = "Follow-up"
        apt.symptoms = "Fatigue"
        apt.clinical_notes = sample_md
        db.session.add(apt)
        db.session.commit()

    res = client.get('/appointments/view/format-token-456')
    assert res.status_code == 200
    assert b'<h3 class="cn-h2">Assessment</h3>' in res.data
    assert b'<strong>mild fever</strong>' in res.data
    assert b"<script>alert('xss')</script>" not in res.data
    assert b'&lt;script&gt;' in res.data

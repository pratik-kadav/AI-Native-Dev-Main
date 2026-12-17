import logging
from datetime import datetime, timedelta, timezone
from flask import Blueprint, render_template, redirect, url_for, flash, request, g
from flask_login import current_user
from app.services.appointment_service import AppointmentStateService
from app.services.patient_service import PatientService
from app.validators.appointment_forms import AppointmentBookingSchema
from app.utils import rate_limit, require_token
from app.exceptions import ConflictError, ValidationError

# Add logger
logger = logging.getLogger(__name__)

patient_bp = Blueprint('patient', __name__)

@patient_bp.route('/')
def index():
    """Discovery page: Browse practitioners and departments."""
    department = request.args.get('department')
    practitioners = AppointmentStateService.get_all_practitioners(department=department)
    departments = AppointmentStateService.get_distinct_departments()
    
    return render_template('patient/index.html', practitioners=practitioners, departments=departments, selected_dept=department)

@patient_bp.route('/book', methods=['GET', 'POST'])
def book():
    """Self-booking intake flow."""
    practitioner_id = request.args.get('practitioner_id', type=int) or request.form.get('practitioner_id', type=int)
    # Service layer will raise NotFoundError if practitioner invalid
    practitioner = AppointmentStateService.get_practitioner_optional(practitioner_id) if practitioner_id else None
    
    if request.method == 'POST':
        validated_data = AppointmentBookingSchema.validate(request.form.to_dict())
        patient_id = PatientService.get_or_create_patient(
            validated_data['name'], validated_data['dob'], validated_data['contact_info']
        )
            
        new_apt_dto = AppointmentStateService.book_appointment(
            patient_id=patient_id,
            practitioner_id=practitioner_id,
            start_time=validated_data['start_time'],
            end_time=validated_data['start_time'] + timedelta(minutes=30),
            reason_for_visit=validated_data.get('reason_for_visit'),
            symptoms=validated_data.get('symptoms'),
            user=current_user if current_user.is_authenticated else None
        )
        
        flash("Appointment successfully submitted for verification!", "success")
        return redirect(url_for('patient.confirmation', token=new_apt_dto['secure_token']))
            
    practitioners = AppointmentStateService.get_all_practitioners()
    return render_template('patient/book.html', selected_practitioner=practitioner, practitioners=practitioners)

# --- SECURITY NOTE: Implicit Authentication Pattern ---
# Routes like 'api_book', 'proposal_response', 'confirmation', and 'view_dashboard'
# utilize "implicit authentication." They do not use standard decorators (e.g., @login_required).
# Instead, security is enforced by requiring a cryptographically secure token
# in the request (body or URL). This is intentional for stateless patient flows 
# but should be audited as a centralized security risk if token validation logic drifts.

@patient_bp.route('/api/book', methods=['POST'])
@rate_limit(limit=5, window=60)
def api_book():
    """JSON API endpoint for self-booking."""
    data = request.get_json()
    practitioner_id = request.args.get('practitioner_id', type=int) or (data.get('practitioner_id') if data else None)
    
    if practitioner_id:
        practitioner = AppointmentStateService.get_practitioner_optional(practitioner_id)
        if not practitioner:
            raise ValidationError("Invalid or missing practitioner", "The practitioner ID provided does not correspond to a valid practitioner.")
    
    # Service layer handles validation and raises exceptions automatically
    validated_data = AppointmentBookingSchema.validate(data)
    
    patient_id = PatientService.get_or_create_patient(
        validated_data['name'], validated_data['dob'], validated_data['contact_info']
    )
        
    new_apt_dto = AppointmentStateService.book_appointment(
        patient_id=patient_id,
        practitioner_id=practitioner_id,
        start_time=validated_data['start_time'],
        end_time=validated_data['start_time'] + timedelta(minutes=30),
        reason_for_visit=validated_data.get('reason_for_visit'),
        symptoms=validated_data.get('symptoms'),
        user=current_user if current_user.is_authenticated else None
    )
    
    return {"status": "success", "message": "Appointment submitted!", "token": new_apt_dto['secure_token']}

@patient_bp.route('/api/v1/appointments/proposal-response', methods=['POST'])
@require_token
def proposal_response():
    data = request.get_json()
    if 'accept' not in data:
        raise ValidationError("Missing required field: accept", "Invalid request parameters. Please specify if you accept or decline the proposal.")
    
    if not isinstance(data['accept'], bool):
        raise ValidationError("Invalid field type: accept must be a boolean value.", "Malformed parameter type received.")
        
    apt = g.current_appointment
    
    if apt.status != 'PROPOSED_RESCHEDULE':
        # Raise ConflictError to trigger standardized error handling
        raise ConflictError("Invalid status", "Reschedule cannot be accepted.")
        
    if data.get('accept'):
        AppointmentStateService.process_triage_action(apt.id, 'CONFIRM')
    else:
        AppointmentStateService.reject_reschedule_proposal(apt.id)
            
    return {"message": "Response processed"}

@patient_bp.route('/confirmation/<token>')
@require_token
def confirmation(token):
    """Singular confirmation screen."""
    apt = g.current_appointment
    return render_template('patient/confirmation.html', token=token, apt=apt)

@patient_bp.route('/appointments/view/<token>', methods=['GET', 'POST'])
@require_token
def view_dashboard(token):
    """Stateless Patient Dashboard."""
    apt = g.current_appointment
    
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'cancel':
            AppointmentStateService.cancel_appointment(apt.id, patient_token=token)
            flash("Appointment successfully cancelled.", "success")
        elif action == 'accept_reschedule':
            AppointmentStateService.accept_reschedule_proposal(apt.id)
            flash("Reschedule accepted.", "success")
        return redirect(url_for('patient.view_dashboard', token=token))
            
    apt_start = apt.start_time.replace(tzinfo=timezone.utc)
    now_dt = datetime.now(timezone.utc)
            
    return render_template('patient/dashboard.html', apt=apt, token=token, now=now_dt, start_time=apt_start, timedelta=timedelta)

@patient_bp.route('/settings')
def settings():
    theme = request.cookies.get('theme', 'light')
    return render_template('patient/settings.html', current_theme=theme)


@patient_bp.route('/api/v1/appointments/simplify', methods=['POST'])
@rate_limit(limit=10, window=60)
@require_token
def simplify_clinical_notes():
    """One-time plain-language simplification of a patient's clinical notes."""
    from app.models import db
    from app.services.ai_service import AIService

    apt = g.current_appointment
    if not apt.clinical_notes or not str(apt.clinical_notes).strip():
        raise ValidationError("No clinical notes available", "There are no clinical notes to simplify yet.")

    if apt.simplified_notes:
        return {"status": "success", "simplified": apt.simplified_notes, "cached": True}

    simplified = AIService.simplify_clinical_note(apt.clinical_notes)
    apt.simplified_notes = simplified
    db.session.commit()
    return {"status": "success", "simplified": simplified, "cached": False}

import logging
from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, abort
from flask_login import current_user
from app.services import AppointmentStateService, DashboardService
from app.utils import require_role
from app.exceptions import ForbiddenError, ValidationError

# Add logger
logger = logging.getLogger(__name__)

staff_bp = Blueprint('staff', __name__)

@staff_bp.route('/doctor')
@require_role('PRACTITIONER')
def practitioner_dashboard():
    """Chronological patient queueing panels for the authenticated practitioner."""
    practitioner, active_queue, history = DashboardService.get_practitioner_dashboard_data(current_user.id)
    return render_template('staff/doctor_dashboard.html', queue=active_queue, history=history, doctor=practitioner)

@staff_bp.route('/reception')
@require_role(['CLINIC_RECEPTIONIST', 'CLINIC_ADMINISTRATOR'])
def reception_dashboard():
    """Daily patient ledger, physical room routing, and check-ins."""
    pending_appointments, active_appointments, rooms, patients, practitioners = DashboardService.get_reception_dashboard_data()
    return render_template('staff/reception_dashboard.html', 
                           pending_appointments=pending_appointments,
                           active_appointments=active_appointments,
                           rooms=rooms, 
                           patients=patients,
                           practitioners=practitioners)

@staff_bp.route('/reception/confirm/<int:apt_id>', methods=['POST'])
@require_role(['CLINIC_RECEPTIONIST', 'CLINIC_ADMINISTRATOR'])
def confirm_appointment(apt_id):
    """Staff-level confirmation of pending appointments."""
    AppointmentStateService.confirm_pending_appointment(apt_id)
    flash("Appointment successfully confirmed.", "success")
    return redirect(url_for('staff.reception_dashboard'))

@staff_bp.route('/doctor/charts/<int:apt_id>', methods=['GET', 'POST'])
@require_role(['PRACTITIONER', 'CLINIC_RECEPTIONIST', 'CLINIC_ADMINISTRATOR'])
def view_chart(apt_id):
    """Access check-in charts & append clinical notes safely."""
    practitioner = AppointmentStateService.get_practitioner_by_user(current_user.id) if current_user.role == 'PRACTITIONER' else None
    
    if request.method == 'POST':
        if current_user.role != 'PRACTITIONER' or practitioner is None:
            raise ForbiddenError("Only practitioners can update charts.", "Only practitioners can update charts.")
            
        AppointmentStateService.complete_appointment(apt_id, practitioner.id, request.form.get('clinical_notes'), current_user.id)
        flash("Patient chart successfully updated.", "success")
        return redirect(url_for('staff.practitioner_dashboard'))
                
    practitioner_id = practitioner.id if practitioner is not None else None
    apt = AppointmentStateService.get_appointment_by_id(apt_id, user=current_user, practitioner_id=practitioner_id)
    return render_template('staff/doctor_chart.html', apt=apt)

@staff_bp.route('/reception/checkin/<int:apt_id>', methods=['POST'])
@require_role(['CLINIC_RECEPTIONIST', 'CLINIC_ADMINISTRATOR'])
def checkin_patient(apt_id):
    """Transition scheduled status to checked-in and route physical exam room."""
    room_id = request.form.get('room_id', type=int)
    AppointmentStateService.checkin_appointment(apt_id, room_id, current_user.id)
    flash(f"Patient successfully routed!", "success")
    return redirect(url_for('staff.reception_dashboard'))

@staff_bp.route('/reception/cancel/<int:apt_id>', methods=['POST'])
@require_role(['CLINIC_RECEPTIONIST', 'CLINIC_ADMINISTRATOR'])
def staff_cancel(apt_id):
    """Staff-level cancellation with reason."""
    reason = request.form.get('reason')
    if not reason:
        raise ValidationError("Reason is required", "Reason is required for cancellation.")
        
    AppointmentStateService.process_triage_action(apt_id, action='CANCEL', reason=reason, user=current_user)
    flash("Appointment successfully cancelled.", "success")
    return redirect(url_for('staff.reception_dashboard'))

@staff_bp.route('/reception/reschedule/<int:apt_id>', methods=['POST'])
@require_role(['CLINIC_RECEPTIONIST', 'CLINIC_ADMINISTRATOR'])
def staff_reschedule(apt_id):
    """Staff-level reschedule proposal."""
    new_start_str = request.form.get('new_start_time')
    reason = request.form.get('reason')
    if not new_start_str or not reason:
        raise ValidationError("Invalid input", "Both new time and reason are required.")

    try:
        new_start = datetime.fromisoformat(new_start_str)
    except ValueError:
        raise ValidationError("Invalid date format", "The provided date format is invalid. Please try again.")

    new_end = new_start + timedelta(hours=1)
    
    # Service exceptions (ConflictError, NotFoundError) bubble naturally to app/errors.py
    AppointmentStateService.process_triage_action(
        apt_id, 
        action='RESCHEDULE', 
        new_start=new_start, 
        new_end=new_end, 
        reason=reason, 
        user=current_user
    )
    
    flash("Reschedule proposal submitted.", "success")
    return redirect(url_for('staff.reception_dashboard'))

@staff_bp.route('/api/v1/practitioner/calendar-feed')
@require_role('PRACTITIONER')
def practitioner_calendar_feed():
    start = request.args.get('start')
    end = request.args.get('end')
    
    if not start or not end:
        raise ValidationError("Missing parameters", "Missing start or end parameters")
        
    start_date = datetime.fromisoformat(start)
    end_date = datetime.fromisoformat(end)
    
    practitioner = AppointmentStateService.get_practitioner_by_user(current_user.id)
    appointments = AppointmentStateService.get_practitioner_appointments(practitioner.id, start_date, end_date)
    
    feed = []
    for apt in appointments:
        feed.append({
            "id": apt['id'],
            "title": apt['patient_name'],
            "start": apt['start_time'].isoformat(),
            "end": apt['end_time'].isoformat(),
            "status": apt['status'],
            "extendedProps": {
                "patient_id": apt['patient_id'],
                "room": apt['room_name'] if apt['room_name'] else "Unassigned"
            }
        })
        
    return jsonify(feed)

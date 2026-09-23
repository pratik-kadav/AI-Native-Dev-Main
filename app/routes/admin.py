from datetime import datetime, timedelta
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import current_user
from app.models import db, Appointment, ClinicRoom, Practitioner, AuditLog, Patient
from app.utils import require_role
from app.services.appointment_service import AppointmentStateService
from app.services.dashboard_service import DashboardService
from app.services.audit_service import _create_audit_log
from sqlalchemy.exc import SQLAlchemyError

admin_bp = Blueprint('admin', __name__)

@admin_bp.route('/dashboard')
@require_role('CLINIC_ADMINISTRATOR')
def dashboard():
    """Admin control panel: audit, policy override, triage, and rooms."""
    rooms, practitioners, logs, appointments = DashboardService.get_admin_dashboard_data()
    return render_template('admin/dashboard.html', 
                           rooms=rooms, 
                           practitioners=practitioners, 
                           logs=logs, 
                           appointments=appointments)


@admin_bp.route('/rooms/toggle/<int:room_id>', methods=['POST'])
@require_role('CLINIC_ADMINISTRATOR')
def toggle_room(room_id):
    """Admin-only physical clinic examination room status modification."""
    # ADMIN SAFETY GATE
    if request.form.get('confirm_override') != 'true':
        _create_audit_log(current_user.id, "UNAUTHORIZED_ADMIN_OVERRIDE_ATTEMPT", f"Attempted to toggle room {room_id} without confirmation flag.")
        flash("Confirmation flag missing for administrative override.", "error")
        return redirect(url_for('admin.dashboard'))

    room = AppointmentStateService.toggle_room_status(room_id, current_user.id)
    flash(f"Room '{room.name}' status updated.", "success")
    return redirect(url_for('admin.dashboard'))


@admin_bp.route('/preempt', methods=['POST'])
@require_role('CLINIC_ADMINISTRATOR')
def trigger_preemption():
    """
    Core Flow 3: Emergency Triage Preemption.
    Evicts any appointments occupying the target clinician or room at the requested window.
    """
    # ADMIN SAFETY GATE
    if request.form.get('confirm_override') != 'true':
        _create_audit_log(current_user.id, "UNAUTHORIZED_ADMIN_OVERRIDE_ATTEMPT", "Attempted emergency preemption without confirmation flag.")
        flash("Confirmation flag missing for administrative override.", "error")
        return redirect(url_for('admin.dashboard'))

    room_id = request.form.get('room_id', type=int)
    practitioner_id = request.form.get('practitioner_id', type=int)
    
    # Parse requested duration (typically immediate - e.g. next 1 hour)
    duration_minutes = request.form.get('duration', default=60, type=int)
    start_time = datetime.utcnow()
    end_time = start_time + timedelta(minutes=duration_minutes)
    
    # Run core preemption service (handles atomic evictions & triggers notification payload)
    emergency_apt, bumped_count = AppointmentStateService.emergency_preempt(
        room_id=room_id,
        practitioner_id=practitioner_id,
        start_time=start_time,
        end_time=end_time,
        admin_user=current_user
    )
    
    flash(f"Emergency Preemption Triggered! Evicted {bumped_count} standard slot bookings immediately. Triage Room {room_id} locked for Emergency.", "success")
    return redirect(url_for('admin.dashboard'))

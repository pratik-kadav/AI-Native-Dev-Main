"""
Service responsible for Appointment lifecycle management, status transitions,
and dashboard data aggregation. Orchestrates operations across 
PatientService and BookingService.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app.models import db, Appointment, Patient, Practitioner, ClinicRoom, AuditLog
from .audit_service import _create_audit_log, _log_failure_and_rollback
from .booking_service import BookingService
from app.utils import generate_secure_token
from app.exceptions import NotFoundError, ConflictError, ValidationError, ForbiddenError, HospitalDomainError, BookingConflictError, LockoutHorizonError
import logging

logger = logging.getLogger(__name__)

class AppointmentStateService:
    @staticmethod
    def _to_dto(apt, viewer_role=None):
        """
        Unified DTO converter.
        Masks PHI (reason_for_visit, symptoms, clinical_notes) if viewer_role is not 'PRACTITIONER'.
        """
        actor = apt.actor
        dto = {
            'id': apt.id,
            'patient_id': apt.patient_id,
            'practitioner_id': apt.practitioner_id,
            'room_id': apt.room_id,
            'start_time': apt.start_time,
            'end_time': apt.end_time,
            'status': apt.status,
            'secure_token': apt.secure_token,
            'patient_name': apt.patient.name if apt.patient else None,
            'practitioner_name': apt.practitioner.name if apt.practitioner else None,
            'room_name': apt.room.name if apt.room else None,
            'actor_role': actor.role if actor else None
        }
        
        # PHI Exposure Control:
        # - PRACTITIONER gets full PHI + clinical notes
        # - CLINIC_RECEPTIONIST gets intake complaint/symptoms + boolean note presence (never note text)
        # - Other roles (e.g. ADMIN) remain masked
        has_clinical_notes = bool(apt.clinical_notes and str(apt.clinical_notes).strip())
        if viewer_role == 'PRACTITIONER':
            dto.update({
                'reason_for_visit': apt.reason_for_visit,
                'symptoms': apt.symptoms,
                'clinical_notes': apt.clinical_notes,
                'has_clinical_notes': has_clinical_notes,
            })
        elif viewer_role == 'CLINIC_RECEPTIONIST':
            dto.update({
                'reason_for_visit': apt.reason_for_visit,
                'symptoms': apt.symptoms,
                'has_clinical_notes': has_clinical_notes,
            })
            
        return dto

    @staticmethod
    def book_appointment(patient_id, practitioner_id, start_time, end_time, reason_for_visit, symptoms, user=None):
        """
        Orchestrates appointment booking by delegating conflict checks and 
        creation to BookingService, and handling transaction persistence/audit logging.
        """
        status = 'PENDING_VERIFICATION'
        actor_id = None
        if user and user.is_authenticated:
            actor_id = user.id
            if user.role == 'CLINIC_RECEPTIONIST':
                status = 'SCHEDULED'
        
        try:
            with db.session.begin_nested() as booking_sp:
                new_appointment = BookingService.book_appointment(
                    patient_id=patient_id,
                    practitioner_id=practitioner_id,
                    start_time=start_time,
                    end_time=end_time,
                    reason_for_visit=reason_for_visit,
                    symptoms=symptoms,
                    actor_id=actor_id,
                    status=status
                )
                db.session.add(new_appointment)
                db.session.flush()
            
            db.session.commit()
            return {'id': new_appointment.id, 'secure_token': new_appointment.secure_token}

        except BookingConflictError as e:
            _log_failure_and_rollback(actor_id, patient_id, str(e))
            raise e
        except IntegrityError as e:
            msg = "System encountered a database conflict while processing the booking."
            _log_failure_and_rollback(actor_id, patient_id, msg)
            raise ConflictError(msg, "The requested slot is no longer available.")
        except SQLAlchemyError as e:
            logger.error(f"Database error during booking: {str(e)}", exc_info=True)
            _log_failure_and_rollback(actor_id, patient_id, "Database transaction exception encountered during booking allocation.")
            raise HospitalDomainError("Database error during booking.", "An unexpected error occurred.")

    @staticmethod
    def process_triage_action(appointment_id, action, new_start=None, new_end=None, reason=None, user=None):
        """
        Manages triage-related state transitions for an appointment 
        (Confirm, Reschedule, Cancel).
        """
        apt = Appointment.query.with_for_update().get(appointment_id)
        if not apt:
            raise NotFoundError(f"Appointment {appointment_id} not found.", "The appointment record could not be found.")

        actor_id = user.id if user else None

        if action == 'CONFIRM':
            if apt.status not in ['PENDING_VERIFICATION', 'PROPOSED_RESCHEDULE']:
                raise ConflictError("Invalid status for confirm.", "This appointment is not in a state that can be confirmed.")
            apt.status = 'CONFIRMED'
            _create_audit_log(actor_id, "APPOINTMENT_CONFIRMED", f"Appt {appointment_id} confirmed.")
        elif action == 'RESCHEDULE':
            if apt.status not in ['SCHEDULED', 'CONFIRMED', 'PENDING_VERIFICATION']:
                raise ConflictError("Invalid status for reschedule.", "This appointment cannot be rescheduled due to its current status.")
            apt.status = 'PROPOSED_RESCHEDULE'
            apt.start_time = new_start
            apt.end_time = new_end
            _create_audit_log(actor_id, "APPOINTMENT_RESCHEDULE_PROPOSED", f"Appt {appointment_id} proposed reschedule to {new_start} - {new_end}.")
        elif action == 'CANCEL':
            if apt.status in ['COMPLETED', 'CANCELLED']:
                raise ConflictError("Status prevents cancellation.", "This appointment cannot be cancelled because it is already completed or cancelled.")
            if not reason: raise ValidationError("Reason required", "Please provide a reason for the cancellation.")
            apt.status = 'CANCELLED'
            apt.cancellation_reason = reason
            _create_audit_log(actor_id, "APPOINTMENT_CANCELLED", f"Appt {appointment_id} cancelled: {reason}")
        else:
            raise ValidationError("Invalid action.", "The requested action is not valid.")

        db.session.commit()
        return AppointmentStateService._to_dto(apt, viewer_role=user.role if user else None)

    @staticmethod
    def confirm_pending_appointment(appointment_id):
        apt = Appointment.query.with_for_update().get(appointment_id)
        if not apt:
            raise NotFoundError("Appointment not found.", "We could not find the specified appointment.")
        if apt.status != 'PENDING_VERIFICATION':
            raise ConflictError("Invalid status.", "This appointment cannot be confirmed as it is not pending verification.")
        
        apt.status = 'CONFIRMED'
        _create_audit_log(None, "APPOINTMENT_CONFIRMED", f"Appointment {apt.id} confirmed.")
        db.session.commit()
        return apt.secure_token
    
    @staticmethod
    def cancel_appointment(appointment_id, user=None, patient_token=None, reason=None):
        apt = Appointment.query.with_for_update().get(appointment_id)
        if not apt:
            raise NotFoundError("Appointment not found.", "We could not find the specified appointment.")

        if apt.status in ['COMPLETED', 'CANCELLED']:
            raise ConflictError(f"Status {apt.status} prevents cancellation.", f"This appointment cannot be cancelled.")
        
        # 1. RESTORE THE 'CHECKED_IN' BAN
        if apt.status == 'CHECKED_IN':
            raise ConflictError("Appointments with status CHECKED_IN cannot be cancelled.", "Appointments with status CHECKED_IN cannot be cancelled.")
                
        is_admin_or_staff = user and user.is_authenticated and user.role in ['CLINIC_ADMINISTRATOR', 'CLINIC_RECEPTIONIST']
        
        is_practitioner = False
        if user and user.is_authenticated and user.role == 'PRACTITIONER' and hasattr(user, 'practitioner') and user.practitioner:
            is_practitioner = apt.practitioner_id == user.practitioner.id

        if not (is_admin_or_staff or is_practitioner):
            now = datetime.now(timezone.utc)
            if (apt.start_time.replace(tzinfo=timezone.utc) - now) < timedelta(hours=2):
                raise LockoutHorizonError("Cancellations restricted.", "Cancellations must be made at least 2 hours before the appointment time. Please contact the clinic directly.")
            if not patient_token or apt.secure_token != patient_token:
                raise ForbiddenError("Invalid security token.", "The cancellation token is invalid or unauthorized.")
                    
        apt.status = 'CANCELLED'
        apt.cancellation_reason = reason
        apt.room_id = None
        
        # 2. RESTORE THE AUDIT LEDGER TRAIL
        _create_audit_log(user.id if user else None, "APPOINTMENT_CANCELLED", f"Appointment {apt.id} cancelled: {reason}")
        
        db.session.commit()
        return AppointmentStateService._to_dto(apt, viewer_role=user.role if user else None)

    @staticmethod
    def accept_reschedule_proposal(appointment_id):
        apt = Appointment.query.with_for_update().get(appointment_id)
        if not apt: 
            raise NotFoundError("Apt not found", "Appointment not found.")
        if apt.status != 'PROPOSED_RESCHEDULE':
            raise ConflictError("Invalid status", "Reschedule cannot be accepted.")
        
        apt.status = 'CONFIRMED'
        # Restored missing compliance ledger entry
        _create_audit_log(None, "APPOINTMENT_RESCHEDULE_ACCEPTED", f"Patient accepted reschedule for {appointment_id}")
        db.session.commit()
        return AppointmentStateService._to_dto(apt)

    @staticmethod
    def reject_reschedule_proposal(appointment_id):
        apt = Appointment.query.with_for_update().get(appointment_id)
        if not apt: raise NotFoundError("Apt not found", "Appointment not found.")
        if apt.status != 'PROPOSED_RESCHEDULE':
            raise ConflictError("Invalid status", "Reschedule cannot be rejected.")
        apt.status = 'PENDING_VERIFICATION'
        db.session.commit()
        return AppointmentStateService._to_dto(apt)

    @staticmethod
    def checkin_appointment(appointment_id, room_id, user_id):
        try:
            with db.session.begin_nested():
                apt = Appointment.query.with_for_update().get(appointment_id)
                if not apt:
                    raise NotFoundError("Apt not found.", "Appointment not found.")
                
                if apt.status not in ['SCHEDULED', 'CONFIRMED']:
                    raise ConflictError("Invalid status for check-in.", "Appointment cannot be checked in.")
                
                room = ClinicRoom.query.with_for_update().get(room_id)
                if not room or not room.is_operational:
                    raise ValidationError("Room invalid.", "Room not operational.")
                    
                conflicting_apt = Appointment.query.filter(
                    Appointment.room_id == room_id,
                    Appointment.status == 'CHECKED_IN',
                    Appointment.start_time < apt.end_time,
                    Appointment.end_time > apt.start_time
                ).first()
                
                if conflicting_apt:
                    raise ConflictError("Room already occupied.", "Room already occupied.")
                    
                apt.status = 'CHECKED_IN'
                apt.room_id = room_id
                _create_audit_log(user_id, "APPOINTMENT_CHECKED_IN", f"Appt {appointment_id} checked into Room {room_id}.")
                
            db.session.commit()
            return AppointmentStateService._to_dto(apt)
        except (ValueError, BookingConflictError, NotFoundError, ValidationError, ConflictError):
            db.session.rollback()
            raise
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error("Database error during check-in", exc_info=True)
            raise HospitalDomainError("Database error.", "An unexpected error occurred.")

    @staticmethod
    def complete_appointment(apt_id, practitioner_id, clinical_notes, user_id):
        try:
            with db.session.begin_nested():
                apt = Appointment.query.filter_by(id=apt_id, practitioner_id=practitioner_id).with_for_update().first()
                if not apt: raise NotFoundError("Apt not found.", "Appointment not found.")
                
                if apt.status not in ('CHECKED_IN', 'COMPLETED'):
                    raise ConflictError("Invalid status for completion.", "Appointment cannot be completed.")
                
                was_completed = (apt.status == 'COMPLETED')
                apt.clinical_notes = clinical_notes
                apt.status = 'COMPLETED'
                action = "CLINICAL_NOTES_UPDATED" if was_completed else "APPOINTMENT_COMPLETED"
                detail = f"Clinical notes updated for appointment {apt_id}." if was_completed else f"Appointment {apt_id} marked COMPLETED."
                _create_audit_log(user_id, action, detail)
            
            db.session.commit()
            # For completion, practitioner user_id implies PRACTITIONER role access
            return AppointmentStateService._to_dto(apt, viewer_role='PRACTITIONER')
        except SQLAlchemyError as se:
            db.session.rollback()
            logger.error(f"Database error during completion: {str(se)}", exc_info=True)
            raise HospitalDomainError("Database error during completion.", "An unexpected error occurred.")

    @staticmethod
    def get_practitioner(practitioner_id):
        p = Practitioner.query.get(practitioner_id)
        if not p: raise NotFoundError("Practitioner not found", "Practitioner not found.")
        return p

    @staticmethod
    def get_practitioner_optional(practitioner_id):
        return Practitioner.query.get(practitioner_id)

    @staticmethod
    def get_clinic_room(room_id):
        r = ClinicRoom.query.get(room_id)
        if not r: raise NotFoundError("Room not found", "Room not found.")
        return r

    @staticmethod
    def get_all_practitioners(department=None):
        if department:
            return Practitioner.query.filter_by(department=department).all()
        return Practitioner.query.all()

    @staticmethod
    def get_distinct_departments():
        return [d[0] for d in db.session.query(Practitioner.department).distinct().all()]

    @staticmethod
    def get_appointment_by_token(token):
        apt = Appointment.query.filter_by(secure_token=token).first()
        if not apt:
            raise NotFoundError(f"No apt for token {token}", "Appointment not found.")
        return AppointmentStateService._to_dto(apt)

    @staticmethod
    def get_practitioner_by_user(user_id):
        p = Practitioner.query.filter_by(user_id=user_id).first()
        if not p: raise NotFoundError(f"Practitioner for user {user_id} not found.", "Practitioner not found.")
        return p

    @staticmethod
    def get_appointment_by_id(apt_id, user=None, practitioner_id=None):
        query = Appointment.query.filter_by(id=apt_id)
        if practitioner_id:
            query = query.filter_by(practitioner_id=practitioner_id)
        apt = query.first()
        if not apt: raise NotFoundError("Apt not found.", "Appointment not found.")
        
        # IDOR protection: authorize access
        is_staff_or_admin = user and user.is_authenticated and user.role in ['CLINIC_ADMINISTRATOR', 'CLINIC_RECEPTIONIST']
        
        is_practitioner = False
        if user and user.is_authenticated and user.role == 'PRACTITIONER' and hasattr(user, 'practitioner') and user.practitioner:
            is_practitioner = apt.practitioner_id == user.practitioner.id

        is_owner = user and user.is_authenticated and apt.patient_id == (user.id if hasattr(user, 'id') else None)
        
        if not (is_staff_or_admin or is_owner or is_practitioner):
             raise ForbiddenError("Unauthorized access.", "You are not authorized to view this appointment.")
                 
        # Default to minimal DTO, role-based checks should happen at route level if higher access needed
        return AppointmentStateService._to_dto(apt, viewer_role=user.role if user else None)

    @staticmethod
    def get_practitioner_appointments(practitioner_id, start, end):
        appointments = Appointment.query.filter(
            Appointment.practitioner_id == practitioner_id,
            Appointment.start_time.between(start, end),
            ~Appointment.status.in_(['CANCELLED', 'BUMPED'])
        ).all()
        return [AppointmentStateService._to_dto(apt, viewer_role='PRACTITIONER') for apt in appointments]

    @staticmethod
    def toggle_room_status(room_id, user_id):
        room = ClinicRoom.query.with_for_update().get(room_id)
        if not room: raise NotFoundError("Room not found.", "Room not found.")
        room.is_operational = not room.is_operational
        _create_audit_log(user_id, "ROOM_TOGGLED", f"Clinic Room '{room.name}' status set to {room.is_operational}.")
        db.session.commit()
        return room

    @staticmethod
    def emergency_preempt(room_id, practitioner_id, start_time, end_time, admin_user):
        try:
            with db.session.begin_nested():
                practitioner = Practitioner.query.with_for_update().get(practitioner_id)
                room = ClinicRoom.query.with_for_update().get(room_id)
                if not practitioner or not room:
                    raise NotFoundError("Practitioner or Room not found.", "Invalid room or practitioner.")
                
                overlapping_apts = Appointment.query.filter(
                    (Appointment.room_id == room_id) | (Appointment.practitioner_id == practitioner_id),
                    Appointment.status.in_(['SCHEDULED', 'CHECKED_IN', 'CONFIRMED']),
                    Appointment.start_time < end_time,
                    Appointment.end_time > start_time
                ).with_for_update().all()
                
                bumped_count = 0
                for apt in overlapping_apts:
                    apt.status = 'BUMPED'
                    _create_audit_log(admin_user.id, "APPOINTMENT_EVICTED_EMERGENCY", f"Appointment {apt.id} forcefully evicted.")
                    bumped_count += 1
                    
                emergency_patient = Patient.query.filter_by(name="EMERGENCY_TRIAGE_PATIENT").first()
                if not emergency_patient:
                    emergency_patient = Patient(
                        name="EMERGENCY_TRIAGE_PATIENT",
                        dob=datetime.now(timezone.utc).replace(tzinfo=None).date(),
                        contact_info="EMERGENCY_CONTACT"
                    )
                    db.session.add(emergency_patient)
                    db.session.flush()
                    
                emergency_apt = Appointment(
                    patient_id=emergency_patient.id,
                    practitioner_id=practitioner_id,
                    room_id=room_id,
                    start_time=start_time,
                    end_time=end_time,
                    status='CHECKED_IN',
                    actor_id=admin_user.id,
                    secure_token=generate_secure_token()
                )
                emergency_apt.reason_for_visit = "EMERGENCY TRIAGE PREEMPTION BLOCK"
                emergency_apt.symptoms = "HIGH ACUITY ACCIDENT/URGENT ARRIVAL"
                
                db.session.add(emergency_apt)
                db.session.flush()
                # Ensure relationships are loaded for DTO before closing transaction
                _ = emergency_apt.actor
                dto = AppointmentStateService._to_dto(emergency_apt)
                _create_audit_log(admin_user.id, "EMERGENCY_TRIAGE_PREEMPTION", f"Emergency Preemption block created.")
                
            db.session.commit()
            return dto, bumped_count
        except (NotFoundError, ValidationError, ConflictError) as e:
            db.session.rollback()
            raise e
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error("Database error during preemption: %s", str(e), exc_info=True)
            raise HospitalDomainError(f"Database error during preemption: {str(e)}", "An unexpected database error occurred while processing the preemption.")
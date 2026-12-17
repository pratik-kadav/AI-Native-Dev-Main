"""
Service responsible for aggregating and fetching dashboard data for 
Practitioner, Receptionist, and Admin roles.
"""
from app.models import db, Appointment, Patient, Practitioner, ClinicRoom, AuditLog
from datetime import datetime, timedelta, timezone

class DashboardService:
    @staticmethod
    def get_practitioner_dashboard_data(user_id):
        from app.services.appointment_service import AppointmentStateService
        practitioner = Practitioner.query.filter_by(user_id=user_id).first()
        if not practitioner:
            from app.exceptions import NotFoundError
            raise NotFoundError("Practitioner not found.", "Practitioner not found.")
        
        today_start = datetime.now(timezone.utc).replace(tzinfo=None, hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        active_queue = Appointment.query.filter(
            Appointment.practitioner_id == practitioner.id,
            Appointment.status.in_(['SCHEDULED', 'CHECKED_IN', 'CONFIRMED']),
            Appointment.start_time >= today_start,
            Appointment.start_time < today_end
        ).order_by(Appointment.start_time).all()
        history = Appointment.query.filter(
            Appointment.practitioner_id == practitioner.id,
            Appointment.status == 'COMPLETED'
        ).order_by(Appointment.start_time.desc()).limit(10).all()
        
        return practitioner, [AppointmentStateService._to_dto(apt) for apt in active_queue], [AppointmentStateService._to_dto(apt) for apt in history]

    @staticmethod
    def get_reception_dashboard_data():
        from app.services.appointment_service import AppointmentStateService
        today_start = datetime.now(timezone.utc).replace(tzinfo=None, hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        pending_appointments = Appointment.query.filter(
            Appointment.status == 'PENDING_VERIFICATION'
        ).order_by(Appointment.start_time).all()
        active_appointments = Appointment.query.filter(
            Appointment.start_time >= today_start,
            Appointment.start_time < today_end,
            ~Appointment.status.in_(['PENDING_VERIFICATION', 'CANCELLED', 'BUMPED'])
        ).order_by(Appointment.start_time).all()
        rooms = ClinicRoom.query.filter_by(is_operational=True).all()
        patients = Patient.query.order_by(Patient.name).all()
        practitioners = Practitioner.query.all()
        return (
            [AppointmentStateService._to_dto(apt, viewer_role='CLINIC_RECEPTIONIST') for apt in pending_appointments],
            [AppointmentStateService._to_dto(apt, viewer_role='CLINIC_RECEPTIONIST') for apt in active_appointments],
            rooms,
            patients,
            practitioners,
        )

    @staticmethod
    def get_admin_dashboard_data():
        from app.services.appointment_service import AppointmentStateService
        rooms = ClinicRoom.query.all()
        practitioners = Practitioner.query.all()
        logs = AuditLog.query.order_by(AuditLog.timestamp.desc()).limit(100).all()
        appointments = Appointment.query.order_by(Appointment.start_time.desc()).all()
        return rooms, practitioners, logs, [AppointmentStateService._to_dto(apt) for apt in appointments]

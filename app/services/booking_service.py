"""
Service responsible for booking orchestration, room allocation, and 
conflict detection logic.
"""
from app.models import db, Appointment, ClinicRoom
from app.exceptions import BookingConflictError
from app.utils import generate_secure_token
from .audit_service import _create_audit_log

class BookingService:
    @staticmethod
    def get_available_room(department, start_time, end_time):
        """
        Queries for an available room in the department for the specified time slot.

        Uses pessimistic locking ('with_for_update') on candidate rooms to prevent
        race conditions during room allocation.

        :param department: Department name filter.
        :param start_time: Requested start datetime.
        :param end_time: Requested end datetime.
        :return: ClinicRoom instance if available, otherwise None.
        """
        # ponytail: bottleneck - locks all operational rooms in the department,
        # serializing bookings. Upgrade path: redesign query to perform atomic 
        # room availability check without locking all rooms in the department.
        rooms = ClinicRoom.query.filter_by(department=department, is_operational=True).with_for_update().all()
        for room in rooms:
            overlapping_apt = Appointment.query.filter(
                Appointment.room_id == room.id,
                Appointment.status.in_(['SCHEDULED', 'CHECKED_IN', 'CONFIRMED', 'PENDING_VERIFICATION']),
                Appointment.start_time < end_time,
                Appointment.end_time > start_time
            ).with_for_update().first()

            if not overlapping_apt:
                return room
        return None

    @staticmethod
    def book_appointment(patient_id, practitioner_id, start_time, end_time, reason_for_visit, symptoms, actor_id=None, status='PENDING_VERIFICATION'):
        """
        Performs the complete booking orchestration: validity checks, conflict detection, 
        room allocation, and persistence.
        """
        if start_time >= end_time:
            raise BookingConflictError("Start time must be strictly before end time.")

        # Check for patient-level conflicts (double booking)
        patient_overlap = Appointment.query.filter(
            Appointment.patient_id == patient_id,
            Appointment.status.in_(['SCHEDULED', 'CHECKED_IN', 'CONFIRMED', 'PENDING_VERIFICATION']),
            Appointment.start_time < end_time,
            Appointment.end_time > start_time
        ).first()
        if patient_overlap:
            raise BookingConflictError("Patient has an overlapping active appointment.")

        # Check for practitioner-level conflicts (double booking)
        practitioner_overlap = Appointment.query.filter(
            Appointment.practitioner_id == practitioner_id,
            Appointment.status.in_(['SCHEDULED', 'CHECKED_IN', 'CONFIRMED', 'PENDING_VERIFICATION']),
            Appointment.start_time < end_time,
            Appointment.end_time > start_time
        ).first()
        if practitioner_overlap:
            raise BookingConflictError("Practitioner is double-booked.")
        
        # Room allocation
        from app.models import Practitioner
        practitioner = Practitioner.query.get(practitioner_id)
        room = BookingService.get_available_room(practitioner.department, start_time, end_time)
        
        new_appointment = Appointment(
            patient_id=patient_id,
            practitioner_id=practitioner_id,
            room_id=room.id if room else None,
            actor_id=actor_id,
            start_time=start_time,
            end_time=end_time,
            status=status,
            secure_token=generate_secure_token()
        )
        new_appointment.reason_for_visit = reason_for_visit
        new_appointment.symptoms = symptoms
        
        db.session.add(new_appointment)
        
        room_description = f"Room {room.name}" if room else "No room assigned"
        _create_audit_log(actor_id, f"APPOINTMENT_{status}", f"Appointment {new_appointment.id} created as {status} for Patient {patient_id} in {room_description}.")
        
        db.session.flush()
        return new_appointment

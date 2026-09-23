import logging
import hashlib
import re
from datetime import datetime, timedelta
from sqlalchemy.exc import SQLAlchemyError
from app.models import db, Appointment, Patient, Practitioner, ClinicRoom, AuditLog
from app.utils import generate_secure_token
from app.exceptions import HospitalDomainError, ConflictError, ValidationError, NotFoundError

# Configure logger for security auditing
logger = logging.getLogger(__name__)

# DataIntegrityError is kept here as it is specific to audit chain verification logic.
class DataIntegrityError(HospitalDomainError):
    pass

def _get_last_hash():
    last_log = AuditLog.query.order_by(AuditLog.timestamp.desc()).first()
    return last_log.hash if last_log else "0"

def _create_audit_log(user_id, action, details):
    pattern = re.compile(r'(Patient ID \d+|Patient Name [\w\s]+)', re.IGNORECASE)
    redacted_details = pattern.sub("Patient [REDACTED]", details)

    timestamp = datetime.utcnow()
    parent_hash = _get_last_hash()
    data_to_hash = f"{timestamp}{user_id}{action}{redacted_details}{parent_hash}"
    hash_val = hashlib.sha256(data_to_hash.encode()).hexdigest()

    audit = AuditLog(
        timestamp=timestamp,
        user_id=user_id,
        action=action,
        details=redacted_details,
        hash=hash_val,
        parent_hash=parent_hash
    )
    db.session.add(audit)

def log_appointment_failure(user_id, patient_id, error_message):
    """Centralized failure audit entry point."""
    details = f"Booking failed for Patient {patient_id}: {error_message}"
    _create_audit_log(user_id, "APPOINTMENT_FAILED", details)

def _log_failure_and_rollback(actor_id, patient_id, error_message):
    """Helper to clear poisoned session and write failure log immediately."""
    db.session.rollback()
    try:
        log_appointment_failure(actor_id, patient_id, error_message)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        logger.error(f"Critical failure: Could not persist audit log: {str(e)}")


def verify_audit_ledger():
    """Verifies the integrity of the audit log chain."""
    logs = AuditLog.query.order_by(AuditLog.timestamp.asc()).all()
    prev_hash = "0"
    for log in logs:
        # Recompute hash
        data_to_hash = f"{log.timestamp}{log.user_id}{log.action}{log.details}{prev_hash}"
        expected_hash = hashlib.sha256(data_to_hash.encode()).hexdigest()
        
        if log.hash != expected_hash or log.parent_hash != prev_hash:
            logger.critical("SECURITY ALERT: Audit ledger integrity check failed at log ID %d", log.id)
            return False
        prev_hash = log.hash
    return True

def get_all_logs():
    """Retrieve all audit logs from the database."""
    return AuditLog.query.order_by(AuditLog.timestamp.desc()).all()

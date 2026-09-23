import logging
from app.models import User, Appointment
from app.exceptions import NotFoundError, ForbiddenError

logger = logging.getLogger(__name__)

def get_user_by_username(username):
    user = User.query.filter_by(username=username).first()
    if not user:
        raise NotFoundError("User not found", "User not found.")
    return {'id': user.id, 'username': user.username, 'role': user.role}

def authenticate_user(username, password):
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        return user
    raise ForbiddenError("Authentication failed", "Invalid username or password.")

def verify_patient_token(token: str) -> Appointment:
    """
    Pure service function.
    Validates token, returns the Appointment ORM object or raises DomainError.
    """
    if not token:
        raise ForbiddenError("Token missing.", "Access denied.")
        
    appointment = Appointment.query.filter_by(secure_token=token).first()
    
    if not appointment:
        # NOTE: 404 is safer than 403 to avoid token harvesting/probing.
        raise NotFoundError(f"Invalid token: {token}", "Appointment not found.")
    
    # Force refresh to ensure we have the most current status from the DB
    from app import db
    db.session.refresh(appointment)
        
    return appointment

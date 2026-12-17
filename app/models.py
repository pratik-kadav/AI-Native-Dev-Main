from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.utils import encrypt_phi, decrypt_phi

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # PRACTITIONER, CLINIC_RECEPTIONIST, CLINIC_ADMINISTRATOR
    
    # Relationships
    practitioner = db.relationship('Practitioner', backref='user', uselist=False)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class Practitioner(db.Model):
    __tablename__ = 'practitioners'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    name = db.Column(db.String(150), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='practitioner', lazy=True)
    availabilities = db.relationship('PractitionerAvailability', backref='practitioner', lazy=True)


class PractitionerAvailability(db.Model):
    __tablename__ = 'practitioner_availabilities'
    
    id = db.Column(db.Integer, primary_key=True)
    practitioner_id = db.Column(db.Integer, db.ForeignKey('practitioners.id'), nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)  # 0 = Monday, 6 = Sunday
    start_time = db.Column(db.Time, nullable=False)      # e.g., 09:00:00
    end_time = db.Column(db.Time, nullable=False)        # e.g., 17:00:00


class ClinicRoom(db.Model):
    __tablename__ = 'clinic_rooms'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    department = db.Column(db.String(100), nullable=False)
    is_operational = db.Column(db.Boolean, default=True, nullable=False)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='room', lazy=True)


class Patient(db.Model):
    __tablename__ = 'patients'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    dob = db.Column(db.Date, nullable=False)
    contact_info = db.Column(db.String(150), nullable=False)
    
    # Relationships
    appointments = db.relationship('Appointment', backref='patient', lazy=True)


class Appointment(db.Model):
    __tablename__ = 'appointments'
    
    __table_args__ = (
        db.UniqueConstraint('practitioner_id', 'start_time', name='uq_practitioner_slot'),
        db.UniqueConstraint('room_id', 'start_time', name='uq_room_slot'),
        db.CheckConstraint("status IN ('PENDING_VERIFICATION', 'SCHEDULED', 'CONFIRMED', 'CHECKED_IN', 'COMPLETED', 'BUMPED', 'CANCELLED', 'PROPOSED_RESCHEDULE')", name='check_appointment_status'),
    )

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    practitioner_id = db.Column(db.Integer, db.ForeignKey('practitioners.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('clinic_rooms.id'), nullable=True) # Assigned during check-in
    
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)
    
    status = db.Column(db.String(50), default='SCHEDULED', nullable=False) # SCHEDULED, CHECKED_IN, COMPLETED, BUMPED, CANCELLED
    actor_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    actor = db.relationship('User', foreign_keys=[actor_id])
    secure_token = db.Column(db.String(100), unique=True, nullable=False)
    
    # Protected Health Information (PHI) - Encrypted Storage
    reason_for_visit_encrypted = db.Column(db.Text, nullable=True)
    symptoms_encrypted = db.Column(db.Text, nullable=True)
    clinical_notes_encrypted = db.Column(db.Text, nullable=True)
    simplified_notes_encrypted = db.Column(db.Text, nullable=True)
    
    # Seamless properties for PHI field handling
    @property
    def reason_for_visit(self):
        return decrypt_phi(self.reason_for_visit_encrypted)
        
    @reason_for_visit.setter
    def reason_for_visit(self, value):
        self.reason_for_visit_encrypted = encrypt_phi(value)
        
    @property
    def symptoms(self):
        return decrypt_phi(self.symptoms_encrypted)
        
    @symptoms.setter
    def symptoms(self, value):
        self.symptoms_encrypted = encrypt_phi(value)
        
    @property
    def clinical_notes(self):
        return decrypt_phi(self.clinical_notes_encrypted)
        
    @clinical_notes.setter
    def clinical_notes(self, value):
        self.clinical_notes_encrypted = encrypt_phi(value)
        # Invalidate cached simplified summary whenever the source clinical note changes
        self.simplified_notes_encrypted = None

    @property
    def simplified_notes(self):
        import json
        raw = decrypt_phi(self.simplified_notes_encrypted)
        if not raw:
            return None
        try:
            return json.loads(raw)
        except ValueError:
            return None

    @simplified_notes.setter
    def simplified_notes(self, value):
        import json
        if value is None:
            self.simplified_notes_encrypted = None
        else:
            payload = value if isinstance(value, str) else json.dumps(value)
            self.simplified_notes_encrypted = encrypt_phi(payload)


class AuditLog(db.Model):
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc).replace(tzinfo=None), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='RESTRICT'), nullable=True)
    action = db.Column(db.String(150), nullable=False)
    details = db.Column(db.Text, nullable=False) # STRICT REQUIREMENT: No unencrypted PHI allowed here!
    
    # Cryptographic Ledger
    hash = db.Column(db.String(64), nullable=False)
    parent_hash = db.Column(db.String(64), nullable=False)

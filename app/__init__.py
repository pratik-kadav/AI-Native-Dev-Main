import os
from flask import Flask, jsonify, flash, redirect, url_for, request
from flask_migrate import Migrate
from flask_login import LoginManager
from app.models import db, User
from app.config import Config
from app.errors import register_error_handlers

migrate = Migrate()
login_manager = LoginManager()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def create_app(config_class=Config):
    # Initialize config (triggers validation)
    config = config_class()
    
    app = Flask(__name__, template_folder='../templates', static_folder='../static')
    app.config.from_object(config)
    app.secret_key = config.SECRET_KEY
    
    # Initialize Extensions
    db.init_app(app)
    migrate.init_app(app, db)
    
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message_category = 'info'
    
    # Register Error Handlers
    register_error_handlers(app)

    # Register Jinja Filters
    from app.utils import render_clinical_notes_html
    app.jinja_env.filters['clinical_markdown'] = render_clinical_notes_html
    
    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.patient import patient_bp
    from app.routes.staff import staff_bp
    from app.routes.admin import admin_bp
    from app.routes.admin_audit_logs import audit_logs_bp
    from app.routes.assistant import assistant_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(patient_bp)
    app.register_blueprint(staff_bp, url_prefix='/staff')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(audit_logs_bp)
    app.register_blueprint(assistant_bp)
    
    # Register CLI Commands
    @app.cli.command("seed")
    def seed_command():
        """Seeds minimal, compliant mock data into database."""
        seed_development_data()
        print("Database seeded successfully.")
    
    return app

def seed_development_data():
    """Seeds minimal, compliant mock data into database for verification."""
    from app.models import Practitioner, ClinicRoom, Patient
    from datetime import date
    
    # Check if data already exists
    if User.query.first():
        return
        
    # Seed Staff Users with Zero Permission Bleeding credentials
    admin = User(username="admin", role="CLINIC_ADMINISTRATOR")
    admin.set_password("admin123")
    
    receptionist = User(username="receptionist", role="CLINIC_RECEPTIONIST")
    receptionist.set_password("receptionist123")
    
    doctor_user = User(username="doctor", role="PRACTITIONER")
    doctor_user.set_password("doctor123")
    
    db.session.add_all([admin, receptionist, doctor_user])
    db.session.flush() # Secure IDs
    
    # Seed Practitioner
    dr_alice = Practitioner(user_id=doctor_user.id, name="Dr. Alice Smith", department="Cardiology")
    db.session.add(dr_alice)
    
    # Seed Clinic Rooms
    room1 = ClinicRoom(name="Exam Room A", department="Cardiology", is_operational=True)
    room2 = ClinicRoom(name="Exam Room B", department="Pediatrics", is_operational=True)
    db.session.add_all([room1, room2])
    
    # Seed Dummy Patients for Walk-ins & Self-Booking Simulation
    patient1 = Patient(name="John Doe", dob=date(1990, 5, 15), contact_info="john.doe@example.com")
    patient2 = Patient(name="Jane Smith", dob=date(1985, 8, 22), contact_info="jane.smith@example.com")
    db.session.add_all([patient1, patient2])
    
    db.session.commit()

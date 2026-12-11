import os
import pytest
from app import create_app, db
from app.models import User, Practitioner, PractitionerAvailability, ClinicRoom, Appointment, Patient, AuditLog
from app.config import Config
from cryptography.fernet import Fernet

def normalize_postgres_url(db_url):
    """Normalize postgres:// to postgresql:// for SQLAlchemy."""
    if db_url and db_url.startswith('postgres://'):
        return db_url.replace('postgres://', 'postgresql://', 1)
    return db_url

def get_db_uri():
    # 1. Use TEST_DATABASE_URL if explicitly provided, or DATABASE_URL in CI.
    # 2. Locally, default to in-memory SQLite so pytest never drops the dev PostgreSQL database.
    db_url = os.environ.get("TEST_DATABASE_URL")
    if not db_url and os.environ.get("CI"):
        db_url = os.environ.get("DATABASE_URL")
    return normalize_postgres_url(db_url or 'sqlite:///:memory:')

# Ensure required env vars are set for Config validation
os.environ['FLASK_SECRET_KEY'] = 'test-secret'
os.environ['PHI_ENCRYPTION_KEY'] = Fernet.generate_key().decode()

class TestConfig(Config):
    TESTING = True
    # CRITICAL FIX: Explicitly disable Flask-Limiter tracking for the test context
    RATELIMIT_ENABLED = False
    SQLALCHEMY_DATABASE_URI = get_db_uri()
    PHI_ENCRYPTION_KEY = os.environ['PHI_ENCRYPTION_KEY']
    SECRET_KEY = os.environ['FLASK_SECRET_KEY']

@pytest.fixture(scope='function')
def app():
    print("DEBUG: Creating app")
    app = create_app(TestConfig)
    app.config['SECRET_KEY'] = 'test-secret'
    app.secret_key = 'test-secret'

    with app.app_context():
        # Create all tables in the new database
        db.create_all()
        
        print("DEBUG: Clearing DB")
        # Clear database explicitly in reverse dependency order
        db.session.query(AuditLog).delete()
        db.session.query(Appointment).delete()
        db.session.query(Patient).delete()
        db.session.query(PractitionerAvailability).delete()
        db.session.query(Practitioner).delete()
        db.session.query(ClinicRoom).delete()
        db.session.query(User).delete()
        db.session.commit()
        
        print("DEBUG: Seeding DB")
        doctor_user = User(username="dr_test", role="PRACTITIONER")
        doctor_user.set_password("pass")
        admin_user = User(username="admin_test", role="CLINIC_ADMINISTRATOR")
        admin_user.set_password("pass")
        db.session.add_all([doctor_user, admin_user])
        db.session.flush()

        dr = Practitioner(user_id=doctor_user.id, name="Dr. Test", department="Cardiology")
        room1 = ClinicRoom(name="Test Room 1", department="Cardiology", is_operational=True)
        room2 = ClinicRoom(name="Test Room 2", department="Cardiology", is_operational=True)
        db.session.add_all([dr, room1, room2])
        db.session.commit()
        
        yield app
        # Optional: Clean up after test
        print("DEBUG: Dropping all tables")
        try:
            db.session.remove()
            db.engine.dispose()
            db.drop_all()
        except Exception:
            db.session.rollback()
            raise
        finally:
            db.session.remove()
            db.engine.dispose()
        print("DEBUG: Tables dropped")

@pytest.fixture(scope='function')
def client(app):
    return app.test_client()

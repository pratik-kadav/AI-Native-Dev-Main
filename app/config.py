import os
from dotenv import load_dotenv

load_dotenv(override=True)

class Config:
    def __init__(self):
        self._validate_config()

    def _validate_config(self):
        if os.environ.get('CI'):
            return
        if not os.environ.get('FLASK_SECRET_KEY'):
            raise RuntimeError("CRITICAL: FLASK_SECRET_KEY environment variable is missing.")
        if not os.environ.get('PHI_ENCRYPTION_KEY'):
            raise RuntimeError("CRITICAL: PHI_ENCRYPTION_KEY environment variable is missing.")

    SECRET_KEY = os.environ.get('FLASK_SECRET_KEY')
    
    # PostgreSQL Configuration
    # Fallback to in-memory SQLite if running in test environment
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')
    if not SQLALCHEMY_DATABASE_URI:
        if os.environ.get('PYTEST_CURRENT_TEST') or os.environ.get('FLASK_ENV') == 'testing' or os.environ.get('CI'):
            SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
        else:
            raise RuntimeError("CRITICAL: DATABASE_URL environment variable is missing.")
            
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Cryptographic Key for PHI Protection
    PHI_ENCRYPTION_KEY = os.environ.get('PHI_ENCRYPTION_KEY')
    
    # Business Logic Constants
    LOCKOUT_HORIZON_HOURS = 2
    SLOT_DURATION_MINUTES = 30

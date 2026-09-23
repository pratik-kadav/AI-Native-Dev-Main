import pytest
from app import create_app
from app.config import Config

class TestConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:' # Use in-memory DB for tests

def test_app_initialization():
    """Verify the Flask application factory initializes without error."""
    app = create_app(TestConfig)
    assert app is not None
    assert app.config['TESTING'] is True

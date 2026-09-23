from app import db

def is_postgresql():
    """Gate tests on the capability of the bound engine."""
    # Ensure app is initialized before checking engine
    try:
        return db.engine.dialect.name == 'postgresql'
    except Exception:
        return False

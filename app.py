from app import create_app
import os

# Require a secure key for production
if not os.environ.get('FLASK_SECRET_KEY'):
    raise RuntimeError("CRITICAL: FLASK_SECRET_KEY environment variable is not set.")

app = create_app()

if __name__ == '__main__':
    # Run in debug mode for development
    app.run(debug=True, port=5000)

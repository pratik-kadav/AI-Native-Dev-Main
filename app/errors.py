from flask import jsonify, request, flash, redirect, url_for, current_app
from app.exceptions import (
    HospitalDomainError, NotFoundError, ConflictError, 
    ValidationError, ForbiddenError, BookingConflictError, AIServiceError
)
from app.models import db

DOMAIN_TO_HTTP = {
    NotFoundError: 404,
    ConflictError: 409,
    BookingConflictError: 409,
    ValidationError: 400,
    ForbiddenError: 403,
    AIServiceError: 502
}

def register_error_handlers(app):
    @app.errorhandler(HospitalDomainError)
    def handle_domain_error(e):
        status_code = 500  # Safe default fallback
        for exception_class, code in DOMAIN_TO_HTTP.items():
            if isinstance(e, exception_class):
                status_code = code
                break
        
        # 1. API Response
        if request.path.startswith('/api/') or request.is_json or '/calendar-feed' in request.path:
            response = {
                "status": "error",
                "code": status_code,
                "message": e.message,
                "user_message": e.user_message
            }
            # Append validation errors if present
            if hasattr(e, 'errors'):
                response['errors'] = e.errors
            return jsonify(response), status_code
        
        # 2. UI Response
        flash(e.user_message, "error")
        return redirect(request.referrer or url_for('patient.index'))

    # Global fallback for unhandled 500s
    @app.errorhandler(Exception)
    def handle_unexpected_error(e):
        # 1. Forward HospitalDomainError if it escaped the specific handler
        if isinstance(e, HospitalDomainError):
            return handle_domain_error(e)

        # 2. Handle Werkzeug HTTPExceptions (like 404, 400 Bad Request)
        from werkzeug.exceptions import HTTPException
        if isinstance(e, HTTPException):
            status_code = e.code
            message = e.description
            if request.path.startswith('/api/') or request.is_json or '/calendar-feed' in request.path:
                # Always return a valid JSON response dict
                return jsonify({
                    "status": "error", 
                    "code": status_code, 
                    "message": message or "An error occurred"
                }), status_code
            return e
            
        # 3. Handle actual unexpected 500s
        db.session.rollback()
        current_app.logger.error(f"Unhandled Exception: {str(e)}", exc_info=True)
        
        if request.path.startswith('/api/') or request.is_json or '/calendar-feed' in request.path:
            return jsonify({"status": "error", "code": 500, "message": "Internal error"}), 500
        
        flash("An unexpected error occurred. Please contact support.", "error")
        return redirect(url_for('patient.index'))


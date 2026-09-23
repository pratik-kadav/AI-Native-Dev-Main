from flask import Blueprint, render_template, abort
from flask_login import login_required, current_user
from app.services import audit_service

audit_logs_bp = Blueprint('audit_logs', __name__)

@audit_logs_bp.route('/admin/audit-logs', methods=['GET'])
@login_required
def view_audit_logs():
    # Enforce role-based access control
    if current_user.role != 'CLINIC_ADMINISTRATOR':
        abort(403)
        
    # Retrieve logs from service layer
    logs = audit_service.get_all_logs()
    
    return render_template('admin_audit_logs.html', logs=logs)

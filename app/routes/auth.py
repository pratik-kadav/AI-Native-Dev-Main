from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.models import db
from app.services import auth_service
from app.exceptions import ForbiddenError

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect_by_role(current_user.role)
        
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        try:
            user = auth_service.authenticate_user(username, password)
            if user:
                login_user(user)
                flash(f"Welcome back, {user.username}!", "success")
                return redirect_by_role(user.role)
            else:
                flash("Invalid username or password.", "error")
        except ForbiddenError as e:
            flash(e.user_message, "error")
            return render_template('auth/login.html')
            
    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))

def redirect_by_role(role):
    """Enforces zero permission bleeding by immediately segregating login landing pads."""
    if role == 'CLINIC_ADMINISTRATOR':
        return redirect(url_for('admin.dashboard'))
    elif role == 'CLINIC_RECEPTIONIST':
        return redirect(url_for('staff.reception_dashboard'))
    elif role == 'PRACTITIONER':
        return redirect(url_for('staff.practitioner_dashboard'))
    return redirect(url_for('patient.index'))

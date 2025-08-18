from flask import render_template, request, redirect, url_for, flash
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.web import bp
from app.web.auth import require_auth
from app.models.user import User, UserRole

@bp.route('/supervisor/dashboard')
@require_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def supervisor_dashboard(user):
    """Supervisor dashboard page"""
    return render_template('supervisor/dashboard.html', user=user)

@bp.route('/supervisor/staff-management')
@require_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def supervisor_staff_management(user):
    """Staff management page"""
    return render_template('supervisor/staff_management.html', user=user)

@bp.route('/supervisor/room-assignments')
@require_auth([UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def room_assignments(user):
    """Room assignments page"""
    try:
        print(f"✅ Room assignments accessed by user {user.id}")
        return render_template('supervisor/room_assignment.html', user=user)
    except Exception as e:
        print(f"❌ Error in room_assignments: {e}")
        flash('Error loading room assignments', 'error')
        return redirect(url_for('web.supervisor_dashboard'))

@bp.route('/supervisor/analytics')
@require_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def supervisor_analytics(user):
    """Analytics dashboard page"""
    return render_template('supervisor/analytics.html', user=user)
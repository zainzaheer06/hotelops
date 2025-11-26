# ========================================
# Updated app/web/front_office.py - Complete Web Routes
# ========================================

from flask import render_template, request, redirect, url_for, flash, current_app
from app.web import bp
from app.web.auth import require_auth
from app.models.user import UserRole
from app.models.guest_request import GuestRequest
from app.models.room import Room
from app import db

@bp.route('/front-office/dashboard')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def front_office_dashboard(user):
    """Front office dashboard page"""
    try:
        print(f"✅ Front office dashboard accessed by user {user.id}")
        return render_template('front_office/dashboard.html', user=user)
    except Exception as e:
        print(f"❌ Error in front_office_dashboard: {e}")
        current_app.logger.error(f"Front office dashboard error: {str(e)}")
        flash('Error loading dashboard', 'error')
        return redirect(url_for('web.login'))

@bp.route('/front-office/check-in', methods=['GET'])
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def check_in(user):
    """Check-in page"""
    try:
        print(f"✅ Check-in page accessed by user {user.id}")
        return render_template('front_office/check_in.html', user=user)
    except Exception as e:
        print(f"❌ Error in check_in: {e}")
        current_app.logger.error(f"Check-in page error: {str(e)}")
        flash('Error loading check-in page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/check-out', methods=['GET'])
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def check_out(user):
    """Check-out page"""
    try:
        print(f"✅ Check-out page accessed by user {user.id}")
        return render_template('front_office/check_out.html', user=user)
    except Exception as e:
        print(f"❌ Error in check_out: {e}")
        current_app.logger.error(f"Check-out page error: {str(e)}")
        flash('Error loading check-out page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/guest-requests')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def guest_requests(user):
    """Guest requests list page"""
    try:
        print(f"✅ Guest requests list page accessed by user {user.id}")
        return render_template('front_office/guest_requests.html', user=user)
    except Exception as e:
        print(f"❌ Error in guest_requests: {e}")
        current_app.logger.error(f"Guest requests page error: {str(e)}")
        flash('Error loading guest requests page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/guest-requests/<int:request_id>')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def guest_request_detail(user, request_id):
    """Guest request detail page"""
    try:
        print(f"✅ Guest request detail page accessed by user {user.id} for request {request_id}")
        
        # Get the specific guest request - relationships will be loaded automatically
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        
        if not guest_request:
            print(f"❌ Guest request {request_id} not found")
            flash('Guest request not found', 'error')
            return redirect(url_for('web.guest_requests'))
        
        # Verify the request has a room and belongs to the user's property
        if not guest_request.room:
            print(f"❌ Guest request {request_id} has no room")
            flash('Invalid guest request - no room assigned', 'error')
            return redirect(url_for('web.guest_requests'))
            
        if guest_request.room.property_id != user.property_id:
            print(f"❌ Access denied - request property {guest_request.room.property_id} != user property {user.property_id}")
            flash('Access denied to this guest request', 'error')
            return redirect(url_for('web.guest_requests'))
        
        print(f"✅ Rendering detail page for request {request_id}")
        return render_template('front_office/guest_request_detail.html', 
                             user=user, 
                             guest_request=guest_request)
    except Exception as e:
        import traceback
        print(f"❌ Error in guest_request_detail: {e}")
        print(traceback.format_exc())
        current_app.logger.error(f"Guest request detail error: {str(e)}")
        flash('Error loading guest request details', 'error')
        return redirect(url_for('web.guest_requests'))

@bp.route('/front-office/guest-requests/new')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def new_guest_request(user):
    """New guest request form page"""
    try:
        print(f"✅ New guest request page accessed by user {user.id}")
        
        # Get template data if provided
        template_type = request.args.get('template')
        original_id = request.args.get('original_id')
        guest_id = request.args.get('guest_id')
        room_id = request.args.get('room_id')
        
        template_data = {}
        if template_type and original_id:
            original_request = GuestRequest.query.get(original_id)
            if original_request and original_request.room.property_id == user.property_id:
                template_data = {
                    'template_type': template_type,
                    'original_request': original_request,
                    'guest_id': guest_id,
                    'room_id': room_id,
                    'title': request.args.get('title', ''),
                    'description': request.args.get('description', ''),
                    'type': request.args.get('type', '')
                }
        
        return render_template('front_office/new_guest_request.html', 
                             user=user, 
                             template_data=template_data)
    except Exception as e:
        print(f"❌ Error in new_guest_request: {e}")
        current_app.logger.error(f"New guest request error: {str(e)}")
        flash('Error loading new request form', 'error')
        return redirect(url_for('web.guest_requests'))

@bp.route('/front-office/guests/<int:guest_id>/history')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def guest_history(user, guest_id):
    """Guest history page"""
    try:
        print(f"✅ Guest history page accessed by user {user.id} for guest {guest_id}")
        
        from app.models.user import Guest
        
        # Get the guest
        guest = Guest.query.get(guest_id)
        if not guest:
            flash('Guest not found', 'error')
            return redirect(url_for('web.guest_requests'))
        
        # Verify guest belongs to user's property
        if guest.room and guest.room.property_id != user.property_id:
            flash('Access denied to this guest', 'error')
            return redirect(url_for('web.guest_requests'))
        
        # Get all requests for this guest
        guest_requests = GuestRequest.query.filter_by(guest_id=guest_id).order_by(
            GuestRequest.created_at.desc()
        ).all()
        
        return render_template('front_office/guest_history.html', 
                             user=user, 
                             guest=guest,
                             guest_requests=guest_requests)
    except Exception as e:
        print(f"❌ Error in guest_history: {e}")
        current_app.logger.error(f"Guest history error: {str(e)}")
        flash('Error loading guest history', 'error')
        return redirect(url_for('web.guest_requests'))

@bp.route('/front-office/room-status')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def room_status(user):
    """Room status page"""
    try:
        print(f"✅ Room status page accessed by user {user.id}")
        return render_template('front_office/room_status.html', user=user)
    except Exception as e:
        print(f"❌ Error in room_status: {e}")
        current_app.logger.error(f"Room status page error: {str(e)}")
        flash('Error loading room status page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

# Additional routes for better navigation
@bp.route('/front-office/billing')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def billing(user):
    """Billing management page"""
    try:
        print(f"✅ Billing page accessed by user {user.id}")
        return render_template('front_office/billing.html', user=user)
    except Exception as e:
        print(f"❌ Error in billing: {e}")
        current_app.logger.error(f"Billing page error: {str(e)}")
        flash('Error loading billing page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/reports')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def reports(user):
    """Reports page"""
    try:
        print(f"✅ Reports page accessed by user {user.id}")
        return render_template('front_office/reports.html', user=user)
    except Exception as e:
        print(f"❌ Error in reports: {e}")
        current_app.logger.error(f"Reports page error: {str(e)}")
        flash('Error loading reports page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/reservations')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def reservations(user):
    """Reservations management page"""
    try:
        print(f"✅ Reservations page accessed by user {user.id}")
        return render_template('front_office/reservations.html', user=user)
    except Exception as e:
        print(f"❌ Error in reservations: {e}")
        current_app.logger.error(f"Reservations page error: {str(e)}")
        flash('Error loading reservations page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

# Alternative route names for compatibility
@bp.route('/front-office/guest-requests-page')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])  
def guest_requests_page(user):
    """Alternative route name for guest requests - redirects to main route"""
    return redirect(url_for('web.guest_requests'))

@bp.route('/front-office/check-in-page')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def check_in_page(user):
    """Alternative route name for check-in - redirects to main route"""
    return redirect(url_for('web.check_in'))

@bp.route('/front-office/check-out-page')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def check_out_page(user):
    """Alternative route name for check-out - redirects to main route"""
    return redirect(url_for('web.check_out'))

@bp.route('/front-office/room-status-page')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def room_status_page(user):
    """Alternative route name for room status - redirects to main route"""
    return redirect(url_for('web.room_status'))
from flask import render_template, request, redirect, url_for, flash, session, jsonify, current_app
from app.web import bp
from app.web.auth import require_auth
from app.models.user import User, UserRole
from app.models.room import Room
from app.models.guest_request import GuestRequest, RequestStatus, RequestType
from app.models.user import Guest
from app.services.notification_service import NotificationService
from app.services.room_service import RoomService
from app import db
from datetime import datetime, date
import uuid

@bp.route('/front-office')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def front_office_main(user):
    """Front office main landing page"""
    return render_template('front_office/dashboard.html', user=user)

@bp.route('/front-office/dashboard')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def front_office_dashboard(user):
    """Front office dashboard page"""
    try:
        # Get dashboard data
        property_id = user.property_id
        today = date.today()
        
        # Room statistics
        total_rooms = Room.query.filter_by(property_id=property_id).count()
        available_rooms = Room.query.filter(
            Room.property_id == property_id,
            Room.status == 'vacant_clean'
        ).count()
        
        # Guest requests
        pending_requests = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.status.in_([RequestStatus.PENDING, RequestStatus.ACKNOWLEDGED]),
            db.func.date(GuestRequest.created_at) == today
        ).count()
        
        # Recent requests
        recent_requests = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at >= datetime.now().replace(hour=0, minute=0, second=0)
        ).order_by(GuestRequest.created_at.desc()).limit(10).all()
        
        # Check-ins/check-outs today
        checkins_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_in_date) == today
        ).count()
        
        checkouts_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_out_date) == today
        ).count()
        
        dashboard_data = {
            'occupancy': {
                'total_rooms': total_rooms,
                'available_rooms': available_rooms,
                'occupied_rooms': total_rooms - available_rooms,
                'occupancy_rate': round(((total_rooms - available_rooms) / total_rooms * 100) if total_rooms > 0 else 0, 1)
            },
            'requests': {
                'pending_requests': pending_requests,
                'recent_requests': [req.to_dict() for req in recent_requests]
            },
            'guest_activity': {
                'checkins_today': checkins_today,
                'checkouts_today': checkouts_today
            },
            'date': today.isoformat()
        }
        
        return render_template('front_office/dashboard.html', user=user, dashboard_data=dashboard_data)
        
    except Exception as e:
        current_app.logger.error(f"Front office dashboard error: {str(e)}")
        flash('Error loading dashboard data', 'error')
        return render_template('front_office/dashboard.html', user=user, dashboard_data={})

@bp.route('/front-office/room-status')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def room_status(user):
    """Room status management page"""
    try:
        print(f"✅ Room status accessed by user {user.id}")
        return render_template('front_office/room_status.html', user=user)
    except Exception as e:
        print(f"❌ Error in room_status: {e}")
        current_app.logger.error(f"Room status error: {str(e)}")
        flash('Error loading room status', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/guest-requests')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def guest_requests(user):
    """Guest requests management page"""
    try:
        print(f"✅ Guest requests accessed by user {user.id}")
        return render_template('front_office/guest_requests.html', user=user)
    except Exception as e:
        print(f"❌ Error in guest_requests: {e}")
        current_app.logger.error(f"Guest requests error: {str(e)}")
        flash('Error loading guest requests', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/guest-requests/<int:request_id>')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def guest_request_detail(user, request_id):
    """Guest request detail page"""
    try:
        guest_request = GuestRequest.query.get_or_404(request_id)
        
        # Check if user has access to this request
        if user.property_id != guest_request.room.property_id:
            flash('Access denied to this request', 'error')
            return redirect(url_for('web.guest_requests'))
        
        return render_template('front_office/guest_request_detail.html', 
                             user=user, 
                             guest_request=guest_request)
    except Exception as e:
        current_app.logger.error(f"Error loading guest request detail: {e}")
        flash('Guest request not found', 'error')
        return redirect(url_for('web.guest_requests'))

@bp.route('/front-office/check-in')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def check_in(user):
    """Guest check-in page"""
    try:
        print(f"✅ Check-in accessed by user {user.id}")
        return render_template('front_office/check_in.html', user=user)
    except Exception as e:
        print(f"❌ Error in check_in: {e}")
        current_app.logger.error(f"Check-in error: {str(e)}")
        flash('Error loading check-in page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/check-out')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def check_out(user):
    """Guest check-out page"""
    try:
        print(f"✅ Check-out accessed by user {user.id}")
        return render_template('front_office/check_out.html', user=user)
    except Exception as e:
        print(f"❌ Error in check_out: {e}")
        current_app.logger.error(f"Check-out error: {str(e)}")
        flash('Error loading check-out page', 'error')
        return redirect(url_for('web.front_office_dashboard'))

@bp.route('/front-office/check-in', methods=['POST'])
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def process_check_in(user):
    """Handle guest check-in process"""
    try:
        data = request.get_json() or request.form.to_dict()
        
        # Validate required fields
        required_fields = ['first_name', 'last_name', 'email', 'check_in_date', 'check_out_date', 'room_id']
        if not all(data.get(field) for field in required_fields):
            if request.is_json:
                return jsonify({'error': 'Missing required fields'}), 400
            else:
                flash('Please fill in all required fields', 'error')
                return redirect(url_for('web.check_in'))
        
        # Check room availability
        room = Room.query.get(data.get('room_id'))
        if not room or room.status != 'vacant_clean':
            error_msg = 'Selected room is not available'
            if request.is_json:
                return jsonify({'error': error_msg}), 400
            else:
                flash(error_msg, 'error')
                return redirect(url_for('web.check_in'))
        
        # Create or update guest
        guest_user = User.query.filter_by(email=data['email']).first()
        if not guest_user:
            # Create new guest user
            guest_user = User(
                email=data['email'],
                first_name=data['first_name'],
                last_name=data['last_name'],
                phone=data.get('phone'),
                role=UserRole.GUEST,
                property_id=user.property_id
            )
            # Set a temporary password for the guest
            guest_user.set_password('temp123')
            db.session.add(guest_user)
            db.session.flush()
        
        # Create guest profile if doesn't exist
        guest = Guest.query.filter_by(user_id=guest_user.id).first()
        if not guest:
            # Generate booking reference
            booking_ref = f"BK{datetime.now().strftime('%Y%m%d')}{guest_user.id:04d}"
            
            guest = Guest(
                user_id=guest_user.id,
                booking_reference=booking_ref,
                check_in_date=datetime.fromisoformat(data['check_in_date']),
                check_out_date=datetime.fromisoformat(data['check_out_date']),
                room_id=room.id,
                special_requests=data.get('special_requests')
            )
            db.session.add(guest)
        else:
            # Update existing guest
            guest.room_id = room.id
            guest.check_in_date = datetime.fromisoformat(data['check_in_date'])
            guest.check_out_date = datetime.fromisoformat(data['check_out_date'])
        
        # Update room status
        room.status = 'occupied_clean'
        
        db.session.commit()
        
        # Send notifications
        try:
            NotificationService.notify_guest_checked_in(guest)
        except Exception as notif_error:
            current_app.logger.warning(f"Notification error: {notif_error}")
        
        success_message = f'Guest {guest_user.first_name} {guest_user.last_name} checked in to room {room.number} successfully!'
        
        if request.is_json:
            return jsonify({
                'message': success_message,
                'guest': guest.to_dict(),
                'room': room.to_dict()
            }), 201
        else:
            flash(success_message, 'success')
            return redirect(url_for('web.front_office_dashboard'))
            
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Check-in error: {str(e)}")
        error_message = f'Check-in failed: {str(e)}'
        
        if request.is_json:
            return jsonify({'error': error_message}), 500
        else:
            flash(error_message, 'error')
            return redirect(url_for('web.check_in'))

@bp.route('/front-office/check-out', methods=['POST'])
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def process_check_out(user):
    """Handle guest check-out process"""
    try:
        data = request.get_json() or request.form.to_dict()
        
        # Validate required fields
        if not data.get('guest_id') and not data.get('room_id'):
            if request.is_json:
                return jsonify({'error': 'Guest ID or Room ID required'}), 400
            else:
                flash('Please select a guest to check out', 'error')
                return redirect(url_for('web.check_out'))
        
        # Find guest
        guest = None
        if data.get('guest_id'):
            guest = Guest.query.get(data['guest_id'])
        elif data.get('room_id'):
            guest = Guest.query.filter_by(room_id=data['room_id']).first()
        
        if not guest or not guest.room_id:
            error_msg = 'Guest not found or not currently checked in'
            if request.is_json:
                return jsonify({'error': error_msg}), 404
            else:
                flash(error_msg, 'error')
                return redirect(url_for('web.check_out'))
        
        room = guest.room
        
        # Process checkout
        room.status = 'vacant_dirty'  # Room needs cleaning after checkout
        
        # Clear guest room assignment
        previous_room_id = guest.room_id
        guest.room_id = None
        
        # Add checkout metadata if provided
        if data.get('checkout_notes'):
            room.notes = data['checkout_notes']
        
        db.session.commit()
        
        # Notify housekeeping about dirty room
        try:
            NotificationService.notify_room_needs_cleaning(room)
        except Exception as notif_error:
            current_app.logger.warning(f"Notification error: {notif_error}")
        
        success_message = f'Guest {guest.user.first_name} {guest.user.last_name} checked out from room {room.number} successfully!'
        
        if request.is_json:
            return jsonify({
                'message': success_message,
                'room': room.to_dict(),
                'guest': guest.to_dict()
            }), 200
        else:
            flash(success_message, 'success')
            return redirect(url_for('web.front_office_dashboard'))
            
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Check-out error: {str(e)}")
        error_message = f'Check-out failed: {str(e)}'
        
        if request.is_json:
            return jsonify({'error': error_message}), 500
        else:
            flash(error_message, 'error')
            return redirect(url_for('web.check_out'))
'''
@bp.route('/front-office/billing')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def billing(user):
    """Billing management page"""
    return render_template('front_office/billing.html', user=user)

@bp.route('/front-office/billing/<int:guest_id>')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def guest_billing(user, guest_id):
    """Individual guest billing page"""
    try:
        guest = Guest.query.get_or_404(guest_id)
        
        # Check if user has access to this guest
        if user.property_id != guest.room.property_id:
            flash('Access denied to this guest billing', 'error')
            return redirect(url_for('web.billing'))
        
        return render_template('front_office/guest_billing.html', 
                             user=user, 
                             guest=guest)
    except Exception as e:
        current_app.logger.error(f"Error loading guest billing: {e}")
        flash('Guest billing not found', 'error')
        return redirect(url_for('web.billing'))

@bp.route('/front-office/reports')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def front_office_reports(user):
    """Front office reports page"""
    return render_template('front_office/reports.html', user=user)

@bp.route('/front-office/concierge')
@require_auth(roles=[UserRole.FRONT_OFFICE, UserRole.MANAGER])
def concierge_services(user):
    """Concierge services management page"""
    return render_template('front_office/concierge.html', user=user)
'''
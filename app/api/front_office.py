# ========================================
# Fixed app/api/front_office.py
# ========================================

from flask import request, jsonify, current_app, session
from app import db, socketio
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestStatus
from app.models.room import Room, RoomStatus
from app.models.user import Guest
from app.api import bp
from app.services.notification_service import NotificationService
from datetime import datetime, date, timedelta

def get_authenticated_user():
    """Helper function to get authenticated user from session"""
    user = None
    
    # Try JWT first (for backward compatibility)
    try:
        from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()
        if user_id:
            user = User.query.get(user_id)
    except Exception:
        pass
    
    # If no JWT, try session (main authentication method)
    if not user:
        user_id = session.get('user_id')
        if user_id:
            user = User.query.get(user_id)
    
    return user

def safe_room_status(room):
    """Safely get room status, handling legacy data"""
    try:
        # If room.status is already a RoomStatus enum, return its value
        if hasattr(room.status, 'value'):
            return room.status.value
        
        # If it's a string, try to map it to valid enum values
        status_str = str(room.status).lower()
        
        # Handle legacy status mappings
        status_mappings = {
            'occupied': 'occupied_clean',  # Default occupied to occupied_clean
            'vacant': 'vacant_clean',      # Default vacant to vacant_clean
            'dirty': 'vacant_dirty',
            'clean': 'vacant_clean',
            'maintenance': 'maintenance_required',
            'ooo': 'out_of_order',
            'out_of_order': 'out_of_order',
            'cleaning': 'cleaning_in_progress'
        }
        
        # Try direct mapping first
        if status_str in status_mappings:
            return status_mappings[status_str]
        
        # Try to find matching enum value
        for status_enum in RoomStatus:
            if status_enum.value == status_str:
                return status_enum.value
        
        # Default fallback
        return 'vacant_clean'
        
    except Exception as e:
        current_app.logger.error(f"Error processing room status for room {room.id}: {str(e)}")
        return 'vacant_clean'

@bp.route('/front-office/dashboard', methods=['GET'])
def get_front_office_dashboard():
    """Get front office dashboard data"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Room availability - handle status safely
        total_rooms = Room.query.filter_by(property_id=property_id).count()
        
        # Count available rooms by checking status safely
        available_rooms = 0
        rooms = Room.query.filter_by(property_id=property_id).all()
        for room in rooms:
            status = safe_room_status(room)
            if status == 'vacant_clean':
                available_rooms += 1
        
        # Guest requests today
        pending_requests = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.status.in_([RequestStatus.PENDING, RequestStatus.ACKNOWLEDGED]),
            db.func.date(GuestRequest.created_at) == today
        ).count()
        
        # Check-ins/check-outs today
        checkouts_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_out_date) == today
        ).count()
        
        checkins_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_in_date) == today
        ).count()
        
        # Recent guest requests
        recent_requests = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at >= datetime.now().replace(hour=0, minute=0, second=0)
        ).order_by(GuestRequest.created_at.desc()).limit(10).all()
        
        requests_data = []
        for req in recent_requests:
            try:
                req_dict = req.to_dict()
                req_dict['guest'] = req.guest.to_dict() if req.guest else {}
                req_dict['room'] = req.room.to_dict() if req.room else {}
                requests_data.append(req_dict)
            except Exception as e:
                current_app.logger.error(f"Error processing request {req.id}: {str(e)}")
                continue
        
        dashboard_data = {
            'occupancy': {
                'total_rooms': total_rooms,
                'available_rooms': available_rooms,
                'occupied_rooms': total_rooms - available_rooms,
                'occupancy_rate': round(((total_rooms - available_rooms) / total_rooms * 100) if total_rooms > 0 else 0, 1)
            },
            'requests': {
                'pending_requests': pending_requests,
                'recent_requests': requests_data
            },
            'guest_activity': {
                'checkouts_today': checkouts_today,
                'checkins_today': checkins_today
            },
            'date': today.isoformat(),
            'user': user.to_dict()
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Front office dashboard error: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard data'}), 500

@bp.route('/front-office/rooms', methods=['GET'])
def get_room_status():
    """Get room status data - FIXED VERSION"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Get rooms for the user's property
        rooms = Room.query.filter_by(property_id=property_id).all()
        
        rooms_data = []
        for room in rooms:
            try:
                room_dict = room.to_dict()
                
                # Override status with safe version
                room_dict['status'] = safe_room_status(room)
                
                # Add current guest info if occupied
                status = room_dict['status']
                if status in ['occupied_clean', 'occupied_dirty']:
                    current_guest = Guest.query.filter_by(
                        room_id=room.id
                    ).filter(
                        Guest.check_out_date >= date.today()
                    ).first()
                    
                    if current_guest:
                        room_dict['guest'] = current_guest.to_dict()
                
                rooms_data.append(room_dict)
                
            except Exception as e:
                current_app.logger.error(f"Error processing room {room.id}: {str(e)}")
                # Add room with safe defaults
                rooms_data.append({
                    'id': room.id,
                    'number': room.number,
                    'floor': room.floor,
                    'room_type': getattr(room.room_type, 'value', 'standard') if hasattr(room, 'room_type') else 'standard',
                    'status': 'vacant_clean',
                    'max_occupancy': room.max_occupancy or 2
                })
        
        return jsonify({
            'rooms': rooms_data,
            'property_id': property_id,
            'total_rooms': len(rooms_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Room status error: {str(e)}")
        return jsonify({'error': 'Failed to fetch room status'}), 500

@bp.route('/front-office/available-rooms', methods=['GET'])
def get_available_rooms():
    """Get available rooms for booking (with optional date filtering)"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get property_id or use default
        property_id = getattr(user, 'property_id', None)
        check_in = request.args.get('check_in')
        check_out = request.args.get('check_out')
        
        if property_id:
            rooms = Room.query.filter_by(property_id=property_id).all()
        else:
            rooms = Room.query.all()
        
        available_rooms = []
        
        for room in rooms:
            try:
                # Check if room has clean vacant status
                if hasattr(room.status, 'value'):
                    status_str = room.status.value
                else:
                    status_str = str(room.status)
                
                if 'VACANT_CLEAN' in status_str:
                    room_dict = {
                        'id': room.id,
                        'number': room.number,
                        'floor': room.floor,
                        'room_type': room.room_type.value if hasattr(room.room_type, 'value') else str(room.room_type),
                        'status': status_str,
                        'max_occupancy': getattr(room, 'max_occupancy', 2)
                    }
                    available_rooms.append(room_dict)
            except Exception as e:
                current_app.logger.error(f"Error processing room {room.id}: {str(e)}")
                continue
        
        return jsonify({
            'available_rooms': available_rooms,
            'count': len(available_rooms),
            'total_available': len(available_rooms)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting available rooms: {e}")
        return jsonify({'error': 'Failed to fetch available rooms'}), 500

@bp.route('/front-office/today-activity', methods=['GET'])
def get_today_activity():
    """Get today's activity - NEW ENDPOINT"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Today's check-ins
        checkins_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_in_date) == today
        ).all()
        
        # Today's check-outs
        checkouts_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_out_date) == today
        ).all()
        
        # Today's guest requests
        requests_today = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(GuestRequest.created_at) == today
        ).all()
        
        # Format data safely
        checkins_data = []
        for guest in checkins_today:
            try:
                checkins_data.append({
                    'guest_name': f"{guest.user.first_name} {guest.user.last_name}" if guest.user else "Unknown",
                    'room_number': guest.room.number if guest.room else "N/A",
                    'time': guest.check_in_date.isoformat() if guest.check_in_date else datetime.now().isoformat()
                })
            except Exception as e:
                current_app.logger.error(f"Error processing checkin {guest.id}: {str(e)}")
                continue
        
        checkouts_data = []
        for guest in checkouts_today:
            try:
                checkouts_data.append({
                    'guest_name': f"{guest.user.first_name} {guest.user.last_name}" if guest.user else "Unknown",
                    'room_number': guest.room.number if guest.room else "N/A",
                    'time': guest.check_out_date.isoformat() if guest.check_out_date else datetime.now().isoformat()
                })
            except Exception as e:
                current_app.logger.error(f"Error processing checkout {guest.id}: {str(e)}")
                continue
        
        activity_data = {
            'checkins': checkins_data,
            'checkouts': checkouts_data,
            'requests': [req.to_dict() for req in requests_today],
            'checkins_today': len(checkins_data),
            'checkouts_today': len(checkouts_data),
            'date': today.isoformat()
        }
        
        return jsonify(activity_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Today activity error: {str(e)}")
        return jsonify({'error': 'Failed to fetch today activity'}), 500


@bp.route('/front-office/rooms/<int:room_id>/status', methods=['POST'])
def update_room_status(room_id):
    """Update room status - NEW ENDPOINT"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        # Get the room
        room = Room.query.filter_by(id=room_id, property_id=user.property_id).first()
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        new_status = data['status']
        
        # Validate status
        valid_statuses = [status.value for status in RoomStatus]
        if new_status not in valid_statuses:
            return jsonify({'error': f'Invalid status. Valid options: {valid_statuses}'}), 400
        
        # Update room status
        old_status = safe_room_status(room)
        room.status = RoomStatus(new_status)
        
        # Log the change
        try:
            from app.models.room import RoomStatusHistory
            status_change = RoomStatusHistory(
                room_id=room.id,
                previous_status=RoomStatus(old_status) if old_status in valid_statuses else None,
                new_status=room.status,
                changed_by=user.id,
                reason=data.get('reason', 'Status updated via front office')
            )
            db.session.add(status_change)
        except Exception as e:
            current_app.logger.warning(f"Could not log status change: {str(e)}")
        
        db.session.commit()
        
        # Emit socket event for real-time updates
        try:
            socketio.emit('room_status_updated', {
                'room_id': room.id,
                'room_number': room.number,
                'old_status': old_status,
                'new_status': new_status,
                'updated_by': user.first_name + ' ' + user.last_name
            }, room=f'property_{user.property_id}')
        except Exception as e:
            current_app.logger.warning(f"Could not emit socket event: {str(e)}")
        
        return jsonify({
            'message': 'Room status updated successfully',
            'room': {
                'id': room.id,
                'number': room.number,
                'old_status': old_status,
                'new_status': new_status
            }
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Update room status error: {str(e)}")
        return jsonify({'error': 'Failed to update room status'}), 500

@bp.route('/front-office/check-in', methods=['POST'])
def process_check_in():
    """Process guest check-in - NEW ENDPOINT"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['booking_reference', 'room_id']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields: booking_reference, room_id'}), 400
        
        booking_ref = data['booking_reference']
        room_id = data['room_id']
        
        # Get the room
        room = Room.query.filter_by(id=room_id, property_id=user.property_id).first()
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        # Check if room is available
        room_status = safe_room_status(room)
        if room_status not in ['vacant_clean', 'vacant_dirty']:
            return jsonify({'error': f'Room {room.number} is not available for check-in (Status: {room_status})'}), 400
        
        # Find or create guest record
        # This is a simplified version - you might want to implement proper booking lookup
        guest = Guest.query.filter_by(booking_reference=booking_ref).first()
        
        if not guest:
            # For demo purposes, create a simple guest record
            # In production, you'd lookup from reservation system
            return jsonify({'error': 'Booking reference not found. Please ensure the guest has a valid reservation.'}), 404
        
        # Update guest check-in
        guest.check_in_date = datetime.now()
        guest.room_id = room.id
        
        # Update room status to occupied
        room.status = RoomStatus.OCCUPIED_CLEAN
        
        db.session.commit()
        
        # Emit socket event
        try:
            socketio.emit('guest_checked_in', {
                'room_id': room.id,
                'room_number': room.number,
                'guest_name': f"{guest.user.first_name} {guest.user.last_name}" if guest.user else "Guest",
                'checked_in_by': user.first_name + ' ' + user.last_name
            }, room=f'property_{user.property_id}')
        except Exception as e:
            current_app.logger.warning(f"Could not emit socket event: {str(e)}")
        
        return jsonify({
            'message': 'Check-in successful',
            'room': {
                'id': room.id,
                'number': room.number,
                'status': 'occupied_clean'
            },
            'guest': {
                'name': f"{guest.user.first_name} {guest.user.last_name}" if guest.user else "Guest",
                'booking_reference': booking_ref,
                'check_in_time': guest.check_in_date.isoformat()
            }
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Check-in error: {str(e)}")
        return jsonify({'error': 'Check-in failed'}), 500

@bp.route('/front-office/check-out', methods=['POST'])
def process_check_out():
    """Process guest check-out - NEW ENDPOINT"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'room_id' not in data:
            return jsonify({'error': 'Room ID is required'}), 400
        
        room_id = data['room_id']
        
        # Get the room
        room = Room.query.filter_by(id=room_id, property_id=user.property_id).first()
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        # Check if room is occupied
        room_status = safe_room_status(room)
        if room_status not in ['occupied_clean', 'occupied_dirty']:
            return jsonify({'error': f'Room {room.number} is not occupied (Status: {room_status})'}), 400
        
        # Find current guest
        current_guest = Guest.query.filter_by(room_id=room.id).filter(
            Guest.check_out_date >= date.today()
        ).first()
        
        if not current_guest:
            return jsonify({'error': 'No current guest found in this room'}), 404
        
        # Update guest check-out
        current_guest.check_out_date = datetime.now()
        
        # Deactivate guest user account
        if current_guest.user:
            current_guest.user.is_active = False
            current_app.logger.info(f"Deactivated guest account: {current_guest.user.email}")
        
        # Update room status to vacant dirty (needs cleaning)
        room.status = RoomStatus.VACANT_DIRTY
        
        db.session.commit()
        
        # Emit socket event
        try:
            socketio.emit('guest_checked_out', {
                'room_id': room.id,
                'room_number': room.number,
                'guest_name': f"{current_guest.user.first_name} {current_guest.user.last_name}" if current_guest.user else "Guest",
                'checked_out_by': user.first_name + ' ' + user.last_name
            }, room=f'property_{user.property_id}')
        except Exception as e:
            current_app.logger.warning(f"Could not emit socket event: {str(e)}")
        
        return jsonify({
            'message': 'Check-out successful',
            'room': {
                'id': room.id,
                'number': room.number,
                'status': 'vacant_dirty'
            },
            'guest': {
                'name': f"{current_guest.user.first_name} {current_guest.user.last_name}" if current_guest.user else "Guest",
                'check_out_time': current_guest.check_out_date.isoformat()
            }
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Check-out error: {str(e)}")
        return jsonify({'error': 'Check-out failed'}), 500   

@bp.route('/front-office/search-reservation', methods=['GET'])
def search_reservation():
    """Search for reservations by booking reference or guest name"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        booking_reference = request.args.get('booking_reference', '').strip()
        guest_name = request.args.get('guest_name', '').strip()
        
        if not booking_reference and not guest_name:
            return jsonify({'error': 'Booking reference or guest name is required'}), 400
        
        # Search for guests
        query = Guest.query.join(Room).filter(Room.property_id == user.property_id)
        
        if booking_reference:
            query = query.filter(Guest.booking_reference.ilike(f'%{booking_reference}%'))
        
        if guest_name:
            # Split name and search first/last name
            name_parts = guest_name.lower().split()
            for part in name_parts:
                query = query.join(User).filter(
                    db.or_(
                        User.first_name.ilike(f'%{part}%'),
                        User.last_name.ilike(f'%{part}%')
                    )
                )
        
        reservations = query.all()
        
        reservations_data = []
        for guest in reservations:
            try:
                guest_dict = guest.to_dict()
                guest_dict['user'] = guest.user.to_dict() if guest.user else {}
                guest_dict['room'] = guest.room.to_dict() if guest.room else {}
                reservations_data.append({'guest': guest_dict})
            except Exception as e:
                current_app.logger.error(f"Error processing reservation {guest.id}: {str(e)}")
                continue
        
        return jsonify({
            'reservations': reservations_data,
            'count': len(reservations_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Search reservation error: {str(e)}")
        return jsonify({'error': 'Search failed'}), 500

@bp.route('/front-office/recent-checkins', methods=['GET'])
def get_recent_checkins():
    """Get recent check-ins for today"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Get today's check-ins
        recent_checkins = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_in_date) == today
        ).order_by(Guest.check_in_date.desc()).limit(10).all()
        
        checkins_data = []
        for guest in recent_checkins:
            try:
                checkins_data.append({
                    'guest_name': f"{guest.user.first_name} {guest.user.last_name}" if guest.user else "Unknown",
                    'room_number': guest.room.number if guest.room else "N/A",
                    'check_in_time': guest.check_in_date.isoformat() if guest.check_in_date else datetime.now().isoformat(),
                    'booking_reference': guest.booking_reference or "N/A"
                })
            except Exception as e:
                current_app.logger.error(f"Error processing recent checkin {guest.id}: {str(e)}")
                continue
        
        return jsonify({
            'checkins': checkins_data,
            'count': len(checkins_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Recent checkins error: {str(e)}")
        return jsonify({'error': 'Failed to fetch recent check-ins'}), 500

@bp.route('/front-office/check-in', methods=['POST'])
def process_full_checkin():
    """Process full guest check-in with all details"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['first_name', 'last_name', 'email', 'check_in_date', 'check_out_date', 'room_id']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': f'Missing required fields: {required_fields}'}), 400
        
        # Get the room
        room = Room.query.filter_by(id=data['room_id'], property_id=user.property_id).first()
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        # Check if room is available
        room_status = safe_room_status(room)
        if room_status not in ['vacant_clean', 'vacant_dirty']:
            return jsonify({'error': f'Room {room.number} is not available (Status: {room_status})'}), 400
        
        # Check for existing reservation
        reservation_id = data.get('reservation_id')
        guest_user = None
        guest_record = None
        
        if reservation_id:
            # Use existing reservation
            guest_record = Guest.query.get(reservation_id)
            if guest_record:
                guest_user = guest_record.user
        
        if not guest_user:
            # Check if user with this email already exists
            existing_user = User.query.filter_by(email=data['email']).first()
            
            if existing_user and existing_user.role == UserRole.GUEST:
                # Reactivate existing guest account
                guest_user = existing_user
                guest_user.is_active = True
                guest_user.first_name = data['first_name']
                guest_user.last_name = data['last_name']
                guest_user.phone = data.get('phone')
                guest_user.property_id = user.property_id
            else:
                # Create new user and guest
                guest_user = User(
                    first_name=data['first_name'],
                    last_name=data['last_name'],
                    email=data['email'],
                    phone=data.get('phone'),
                    role=UserRole.GUEST,
                    property_id=user.property_id,
                    is_active=True
                )
                
                # Set password as email (guest can login immediately with their email)
                guest_user.set_password(data['email'])
                db.session.add(guest_user)
            
            db.session.flush()  # Get the user ID
            
            # Create guest record
            booking_ref = f"WI{datetime.now().strftime('%Y%m%d%H%M')}{guest_user.id}"
            guest_record = Guest(
                user_id=guest_user.id,
                booking_reference=booking_ref,
                check_in_date=datetime.strptime(data['check_in_date'], '%Y-%m-%d'),
                check_out_date=datetime.strptime(data['check_out_date'], '%Y-%m-%d'),
                room_id=room.id,
                special_requests=data.get('special_requests'),
                preferences={'number_of_guests': data.get('number_of_guests', 1)}
            )
            db.session.add(guest_record)
        else:
            # Update existing guest record
            guest_record.check_in_date = datetime.strptime(data['check_in_date'], '%Y-%m-%d')
            guest_record.check_out_date = datetime.strptime(data['check_out_date'], '%Y-%m-%d')
            guest_record.room_id = room.id
            if data.get('special_requests'):
                guest_record.special_requests = data['special_requests']
        
        # Update room status to occupied
        room.status = RoomStatus.OCCUPIED_CLEAN
        
        db.session.commit()
        
        # Emit socket event
        try:
            socketio.emit('guest_checked_in', {
                'room_id': room.id,
                'room_number': room.number,
                'guest_name': f"{guest_user.first_name} {guest_user.last_name}",
                'checked_in_by': f"{user.first_name} {user.last_name}"
            }, room=f'property_{user.property_id}')
        except Exception as e:
            current_app.logger.warning(f"Could not emit socket event: {str(e)}")
        
        return jsonify({
            'message': 'Check-in successful',
            'room': {
                'id': room.id,
                'number': room.number,
                'status': 'occupied_clean'
            },
            'guest': {
                'id': guest_record.id,
                'user': guest_user.to_dict(),
                'booking_reference': guest_record.booking_reference,
                'check_in_time': guest_record.check_in_date.isoformat()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Full check-in error: {str(e)}")
        return jsonify({'error': 'Check-in failed'}), 500

@bp.route('/front-office/create-walkin-reservation', methods=['POST'])
def create_walkin_reservation():
    """Create a walk-in reservation"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['guest_name', 'check_in_date', 'check_out_date']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': f'Missing required fields: {required_fields}'}), 400
        
        # Parse guest name
        name_parts = data['guest_name'].strip().split()
        first_name = name_parts[0]
        last_name = ' '.join(name_parts[1:]) if len(name_parts) > 1 else ''
        
        # Create temporary email for walk-in guest
        temp_email = f"walkin.{datetime.now().strftime('%Y%m%d%H%M%S')}@hotel.temp"
        
        # Create user
        guest_user = User(
            first_name=first_name,
            last_name=last_name,
            email=temp_email,
            role=UserRole.GUEST,
            property_id=user.property_id,
            is_active=True
        )
        guest_user.set_password('walkin123')
        db.session.add(guest_user)
        db.session.flush()
        
        # Generate booking reference
        booking_ref = f"WI{datetime.now().strftime('%Y%m%d%H%M')}{guest_user.id}"
        
        # Create guest reservation
        guest_record = Guest(
            user_id=guest_user.id,
            booking_reference=booking_ref,
            check_in_date=datetime.strptime(data['check_in_date'], '%Y-%m-%d'),
            check_out_date=datetime.strptime(data['check_out_date'], '%Y-%m-%d'),
            preferences={'preferred_room_type': data.get('preferred_room_type')}
        )
        db.session.add(guest_record)
        db.session.commit()
        
        return jsonify({
            'message': 'Walk-in reservation created',
            'guest': {
                'id': guest_record.id,
                'user': guest_user.to_dict(),
                'booking_reference': booking_ref,
                'check_in_date': data['check_in_date'],
                'check_out_date': data['check_out_date']
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Walk-in reservation error: {str(e)}")
        return jsonify({'error': 'Failed to create walk-in reservation'}), 500


# ========================================
# Add these missing API endpoints to app/api/front_office.py
# ========================================

@bp.route('/front-office/today-departures', methods=['GET'])
def get_today_departures():
    """Get today's scheduled departures"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Get guests scheduled to check out today
        departures = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_out_date) == today,
            Guest.room_id.isnot(None)  # Only currently checked-in guests
        ).all()
        
        departures_data = []
        for guest in departures:
            try:
                # Check if checkout is overdue (past expected time)
                expected_checkout = guest.check_out_date.replace(hour=11, minute=0)  # 11 AM default
                is_overdue = datetime.now() > expected_checkout
                
                departures_data.append({
                    'guest_id': guest.id,
                    'guest_name': f"{guest.user.first_name} {guest.user.last_name}" if guest.user else "Unknown",
                    'room_number': guest.room.number if guest.room else "N/A",
                    'booking_reference': guest.booking_reference,
                    'expected_checkout': expected_checkout.isoformat(),
                    'status': 'overdue' if is_overdue else 'pending',
                    'nights_stayed': (today - guest.check_in_date.date()).days if guest.check_in_date else 0
                })
            except Exception as e:
                current_app.logger.error(f"Error processing departure {guest.id}: {str(e)}")
                continue
        
        return jsonify({
            'departures': departures_data,
            'count': len(departures_data),
            'date': today.isoformat()
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Today departures error: {str(e)}")
        return jsonify({'error': 'Failed to fetch today departures'}), 500

@bp.route('/front-office/recent-checkouts', methods=['GET'])
def get_recent_checkouts():
    """Get recent check-outs (last 24 hours)"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        yesterday = datetime.now() - timedelta(days=1)
        
        # Get guests who checked out in the last 24 hours
        recent_checkouts = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            Guest.check_out_date >= yesterday,
            Guest.room_id.is_(None)  # Already checked out (room cleared)
        ).order_by(Guest.check_out_date.desc()).limit(10).all()
        
        checkouts_data = []
        for guest in recent_checkouts:
            try:
                checkouts_data.append({
                    'guest_id': guest.id,
                    'guest_name': f"{guest.user.first_name} {guest.user.last_name}" if guest.user else "Unknown",
                    'room_number': guest.room.number if guest.room else "N/A",
                    'checkout_time': guest.check_out_date.isoformat() if guest.check_out_date else datetime.now().isoformat(),
                    'booking_reference': guest.booking_reference,
                    'room_status': safe_room_status(guest.room) if guest.room else 'unknown'
                })
            except Exception as e:
                current_app.logger.error(f"Error processing recent checkout {guest.id}: {str(e)}")
                continue
        
        return jsonify({
            'checkouts': checkouts_data,
            'count': len(checkouts_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Recent checkouts error: {str(e)}")
        return jsonify({'error': 'Failed to fetch recent check-outs'}), 500

@bp.route('/front-office/rooms-needing-attention', methods=['GET'])
def get_rooms_needing_attention():
    """Get rooms that need cleaning or maintenance after checkout"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Get rooms that need attention (vacant_dirty, maintenance_required, cleaning_in_progress)
        attention_statuses = [
            RoomStatus.VACANT_DIRTY,
            RoomStatus.MAINTENANCE_REQUIRED,
            RoomStatus.CLEANING_IN_PROGRESS,
            RoomStatus.OUT_OF_ORDER
        ]
        
        rooms_needing_attention = Room.query.filter(
            Room.property_id == property_id,
            Room.status.in_(attention_statuses)
        ).all()
        
        rooms_data = []
        for room in rooms_needing_attention:
            try:
                status = safe_room_status(room)
                
                # Determine issue type and priority based on status
                issue_type = {
                    'vacant_dirty': 'Needs Cleaning',
                    'maintenance_required': 'Maintenance Required',
                    'cleaning_in_progress': 'Currently Being Cleaned',
                    'out_of_order': 'Out of Order'
                }.get(status, 'Needs Attention')
                
                priority = {
                    'out_of_order': 'urgent',
                    'maintenance_required': 'high',
                    'vacant_dirty': 'normal',
                    'cleaning_in_progress': 'low'
                }.get(status, 'normal')
                
                rooms_data.append({
                    'id': room.id,
                    'number': room.number,
                    'floor': room.floor,
                    'status': status,
                    'issue_type': issue_type,
                    'priority': priority,
                    'room_type': room.room_type.value if hasattr(room.room_type, 'value') else 'standard'
                })
            except Exception as e:
                current_app.logger.error(f"Error processing room {room.id}: {str(e)}")
                continue
        
        return jsonify({
            'rooms': rooms_data,
            'count': len(rooms_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Rooms needing attention error: {str(e)}")
        return jsonify({'error': 'Failed to fetch rooms needing attention'}), 500

@bp.route('/front-office/guest-requests', methods=['GET'])
def get_guest_requests():
    """Get guest requests for front office"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Get active guest requests
        requests = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.status.in_([RequestStatus.PENDING, RequestStatus.ACKNOWLEDGED, RequestStatus.IN_PROGRESS])
        ).order_by(GuestRequest.created_at.desc()).all()
        
        requests_data = []
        for req in requests:
            try:
                req_dict = req.to_dict()
                req_dict['guest'] = req.guest.to_dict() if req.guest else {}
                req_dict['room'] = req.room.to_dict() if req.room else {}
                requests_data.append(req_dict)
            except Exception as e:
                current_app.logger.error(f"Error processing request {req.id}: {str(e)}")
                continue
        
        return jsonify({
            'requests': requests_data,
            'count': len(requests_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Guest requests error: {str(e)}")
        return jsonify({'error': 'Failed to fetch guest requests'}), 500

# Don't forget to add the missing import at the top of the file
# ========================================
# Add these API endpoints to app/api/front_office.py
# ========================================

# ========================================
# Fix the staff-members endpoint in app/api/front_office.py
# Replace the existing get_staff_members function with this fixed version
# ========================================

@bp.route('/front-office/staff-members', methods=['GET'])
def get_staff_members():
    """Get available staff members for assignment"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Get all active staff members for this property
        # Use a more flexible approach to handle different UserRole names
        try:
            # Try to get housekeeping role
            housekeeping_roles = []
            maintenance_roles = []
            front_office_roles = []
            
            # Check available roles dynamically
            for role in UserRole:
                role_name = role.name.lower()
                if 'housekeeping' in role_name or 'cleaning' in role_name:
                    housekeeping_roles.append(role)
                elif 'maintenance' in role_name or 'repair' in role_name:
                    maintenance_roles.append(role)
                elif 'front' in role_name or 'office' in role_name:
                    front_office_roles.append(role)
            
            # Combine all staff roles
            all_staff_roles = housekeeping_roles + maintenance_roles + front_office_roles
            
            # If no specific roles found, get all non-guest roles
            if not all_staff_roles:
                all_staff_roles = [role for role in UserRole if role.name != 'GUEST']
            
        except Exception as e:
            current_app.logger.warning(f"Role detection error: {str(e)}")
            # Fallback: get all users except guests
            all_staff_roles = [role for role in UserRole if 'GUEST' not in role.name]
        
        staff_members = User.query.filter(
            User.property_id == property_id,
            User.is_active == True,
            User.role.in_(all_staff_roles)
        ).all()
        
        staff_data = []
        for staff in staff_members:
            try:
                # Determine department based on role name
                role_name = staff.role.name if hasattr(staff.role, 'name') else str(staff.role)
                
                if 'HOUSEKEEPING' in role_name.upper() or 'CLEANING' in role_name.upper():
                    department = 'Housekeeping'
                elif 'MAINTENANCE' in role_name.upper() or 'REPAIR' in role_name.upper():
                    department = 'Maintenance'
                elif 'FRONT' in role_name.upper() or 'OFFICE' in role_name.upper():
                    department = 'Front Office'
                elif 'MANAGER' in role_name.upper():
                    department = 'Management'
                elif 'SUPERVISOR' in role_name.upper():
                    department = 'Supervision'
                else:
                    department = 'Other'
                
                staff_dict = staff.to_dict()
                staff_info = {
                    'user_id': staff.id,
                    'user': staff_dict,
                    'department': department,
                    'is_available': staff.is_available if hasattr(staff, 'is_available') else True
                }
                staff_data.append(staff_info)
                
            except Exception as e:
                current_app.logger.error(f"Error processing staff {staff.id}: {str(e)}")
                # Add basic info even if there's an error
                try:
                    staff_info = {
                        'user_id': staff.id,
                        'user': {
                            'id': staff.id,
                            'first_name': staff.first_name,
                            'last_name': staff.last_name,
                            'email': staff.email,
                            'role': str(staff.role)
                        },
                        'department': 'Staff'
                    }
                    staff_data.append(staff_info)
                except:
                    continue
        
        return jsonify({
            'staff': staff_data,
            'count': len(staff_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Staff members error: {str(e)}")
        return jsonify({'error': 'Failed to fetch staff members'}), 500




@bp.route('/front-office/guest-requests/<int:request_id>/assign', methods=['POST'])
def assign_guest_request(request_id):
    """Assign a guest request to staff member"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'assigned_to' not in data:
            return jsonify({'error': 'Assigned staff ID is required'}), 400
        
        # Get the request
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        if not guest_request:
            return jsonify({'error': 'Request not found'}), 404
        
        # Verify request belongs to user's property
        if guest_request.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get the staff member
        assigned_staff = User.query.get(data['assigned_to'])
        if not assigned_staff or assigned_staff.property_id != user.property_id:
            return jsonify({'error': 'Staff member not found'}), 404
        
        # Update the request
        guest_request.assigned_to = assigned_staff.id
        guest_request.status = RequestStatus.ACKNOWLEDGED
        guest_request.acknowledged_at = datetime.now()
        
        # Set priority if provided
        if 'priority' in data:
            guest_request.priority = data['priority']
        
        # Add assignment notes
        if 'notes' in data:
            guest_request.staff_notes = data['notes']
        
        db.session.commit()
        
        # Emit socket event with full details
        try:
            # Prepare complete task data
            task_data = {
                'request_id': request_id,
                'title': guest_request.title,
                'description': guest_request.description,
                'room_number': guest_request.room.number if guest_request.room else 'N/A',
                'room_id': guest_request.room.id if guest_request.room else None,
                'type': guest_request.type.value if hasattr(guest_request.type, 'value') else str(guest_request.type),
                'priority': guest_request.priority if hasattr(guest_request, 'priority') else 'normal',
                'assigned_to': f"{assigned_staff.first_name} {assigned_staff.last_name}",
                'assigned_to_id': assigned_staff.id,
                'assigned_by': f"{user.first_name} {user.last_name}",
                'guest': {
                    'name': f"{guest_request.guest.user.first_name} {guest_request.guest.user.last_name}" if guest_request.guest and guest_request.guest.user else 'Unknown'
                } if guest_request.guest else None
            }
            
            # Emit to property room (for dashboard)
            socketio.emit('request_assigned', task_data, room=f'property_{user.property_id}')
            
            # Also emit to the specific staff member's room
            socketio.emit('new_task', task_data, room=f'user_{assigned_staff.id}')
            
            # Notify the guest that their request has been assigned
            if guest_request.guest and guest_request.guest.user_id:
                time_info = ''
                if guest_request.requested_for:
                    time_info = f' for {guest_request.requested_for.strftime("%B %d at %I:%M %p")}'
                
                # Format service type nicely (room_service -> Room Service)
                service_type = guest_request.type.value.replace('_', ' ').title()
                
                guest_notification = {
                    'request_id': request_id,
                    'request_number': guest_request.request_number,
                    'status': 'assigned',
                    'title': f'{service_type} Request Assigned',
                    'message': f'Your request has been assigned to our staff{time_info}',
                    'type': 'status',
                    'timestamp': datetime.now().isoformat(),
                    'scheduled_time': guest_request.requested_for.isoformat() if guest_request.requested_for else None
                }
                # Only emit once to avoid duplicates
                socketio.emit('request_status_changed', guest_notification, room=f'user_{guest_request.guest.user_id}')
            
            print(f"✅ Emitted task assignment to user_{assigned_staff.id} and property_{user.property_id}")
        except Exception as e:
            current_app.logger.warning(f"Could not emit socket event: {str(e)}")
        
        return jsonify({
            'message': 'Request assigned successfully',
            'request': guest_request.to_dict(),
            'assigned_to': assigned_staff.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Assignment error: {str(e)}")
        return jsonify({'error': 'Assignment failed'}), 500

@bp.route('/front-office/guest-requests/<int:request_id>/status', methods=['POST'])
def update_guest_request_status(request_id):
    """Update guest request status"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        # Get the request
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        if not guest_request:
            return jsonify({'error': 'Request not found'}), 404
        
        # Verify request belongs to user's property
        if guest_request.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        new_status = data['status']
        notes = data.get('notes', '')
        
        # Validate status transition
        valid_statuses = [status.value for status in RequestStatus]
        if new_status not in valid_statuses:
            return jsonify({'error': f'Invalid status. Valid options: {valid_statuses}'}), 400
        
        # Update the request
        old_status = guest_request.status
        guest_request.status = RequestStatus(new_status)
        
        # Set timestamps based on status
        now = datetime.now()
        if new_status == 'acknowledged':
            guest_request.acknowledged_at = now
        elif new_status == 'in_progress':
            guest_request.started_at = now
        elif new_status == 'completed':
            guest_request.completed_at = now
        
        # Update notes
        if notes:
            if guest_request.staff_notes:
                guest_request.staff_notes += f"\n\n[{now.strftime('%Y-%m-%d %H:%M')}] {notes}"
            else:
                guest_request.staff_notes = notes
        
        db.session.commit()
        
        # Emit socket events
        try:
            # Emit to property room
            socketio.emit('request_status_updated', {
                'request_id': request_id,
                'old_status': old_status.value,
                'new_status': new_status,
                'updated_by': f"{user.first_name} {user.last_name}"
            }, room=f'property_{user.property_id}')
            
            # Emit to guest-specific room with enhanced notification
            if guest_request.guest and guest_request.guest.user_id:
                # Create status-specific messages
                status_messages = {
                    'acknowledged': 'Your request has been received and acknowledged',
                    'in_progress': 'Your request is being processed',
                    'completed': 'Your request has been completed',
                    'assigned': 'Your request has been assigned to our staff'
                }
                
                # Add time information for bookings
                time_info = ''
                if guest_request.requested_for and new_status in ['acknowledged', 'assigned']:
                    scheduled_time = guest_request.requested_for
                    time_info = f' for {scheduled_time.strftime("%B %d at %I:%M %p")}'
                elif new_status == 'in_progress' and guest_request.type.value in ['TAXI', 'SPA', 'RESTAURANT']:
                    time_info = ' - Estimated arrival: 30 minutes'
                elif new_status == 'completed' and guest_request.requested_for:
                    time_info = f' - Confirmed for {guest_request.requested_for.strftime("%I:%M %p")}'
                
                message = status_messages.get(new_status, f'Status updated to {new_status.replace("_", " ")}')
                message += time_info
                
                # Format service type nicely
                service_type = guest_request.type.value.replace('_', ' ').title()
                
                notification_data = {
                    'request_id': request_id,
                    'request_number': guest_request.request_number,
                    'status': new_status,
                    'title': f'{service_type} Request Update',
                    'message': message,
                    'type': 'status',
                    'timestamp': now.isoformat(),
                    'scheduled_time': guest_request.requested_for.isoformat() if guest_request.requested_for else None
                }
                # Only emit once to avoid duplicates
                socketio.emit('request_status_changed', notification_data, room=f'user_{guest_request.guest.user_id}')
                
                print(f"✅ Sent notification to user_{guest_request.guest.user_id}: {message}")
                
        except Exception as e:
            current_app.logger.warning(f"Could not emit socket event: {str(e)}")
        
        return jsonify({
            'message': 'Request status updated successfully',
            'request': guest_request.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Status update error: {str(e)}")
        return jsonify({'error': 'Status update failed'}), 500

@bp.route('/front-office/guest-requests/<int:request_id>/communicate', methods=['POST'])
def communicate_with_guest(request_id):
    """Send communication to guest about their request"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400
        
        # Get the request
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        if not guest_request:
            return jsonify({'error': 'Request not found'}), 404
        
        # Verify request belongs to user's property
        if guest_request.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        message = data['message']
        method = data.get('method', 'notification')
        
        # In a real implementation, you would integrate with email/SMS services
        # For now, we'll just log the communication
        
        # Create a communication record (you might need to create this model)
        communication_data = {
            'request_id': request_id,
            'staff_id': user.id,
            'guest_id': guest_request.guest.id,
            'method': method,
            'message': message,
            'sent_at': datetime.now()
        }
        
        # Here you would typically:
        # 1. Send actual email/SMS
        # 2. Log to communication table
        # 3. Update request with communication timestamp
        
        # For now, just add to staff notes
        communication_note = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] Communication sent via {method}: {message[:100]}..."
        if guest_request.staff_notes:
            guest_request.staff_notes += f"\n\n{communication_note}"
        else:
            guest_request.staff_notes = communication_note
        
        db.session.commit()
        
        return jsonify({
            'message': 'Communication sent successfully',
            'communication': communication_data
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Communication error: {str(e)}")
        return jsonify({'error': 'Failed to send communication'}), 500

@bp.route('/front-office/guest-requests/<int:request_id>/log-communication', methods=['POST'])
def log_communication(request_id):
    """Log communication with guest"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'communication_type' not in data:
            return jsonify({'error': 'Communication type is required'}), 400
        
        # Get the request
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        if not guest_request:
            return jsonify({'error': 'Request not found'}), 404
        
        # Verify request belongs to user's property
        if guest_request.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        communication_type = data['communication_type']
        message = data.get('message', '')
        timestamp = data.get('timestamp', datetime.now().isoformat())
        
        # Log the communication in staff notes
        log_entry = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] {communication_type.upper()}: {message}"
        if guest_request.staff_notes:
            guest_request.staff_notes += f"\n{log_entry}"
        else:
            guest_request.staff_notes = log_entry
        
        db.session.commit()
        
        return jsonify({
            'message': 'Communication logged successfully'
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Log communication error: {str(e)}")
        return jsonify({'error': 'Failed to log communication'}), 500

@bp.route('/front-office/guest-requests/<int:request_id>/log-activity', methods=['POST'])
def log_activity(request_id):
    """Log activity for guest request"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'activity_type' not in data:
            return jsonify({'error': 'Activity type is required'}), 400
        
        # Get the request
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        if not guest_request:
            return jsonify({'error': 'Request not found'}), 404
        
        # Verify request belongs to user's property
        if guest_request.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        activity_type = data['activity_type']
        description = data.get('description', '')
        
        # Log the activity in staff notes
        log_entry = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] ACTIVITY - {activity_type}: {description}"
        if guest_request.staff_notes:
            guest_request.staff_notes += f"\n{log_entry}"
        else:
            guest_request.staff_notes = log_entry
        
        db.session.commit()
        
        return jsonify({
            'message': 'Activity logged successfully'
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Log activity error: {str(e)}")
        return jsonify({'error': 'Failed to log activity'}), 500

@bp.route('/front-office/guest-requests/<int:request_id>/auto-notify', methods=['POST'])
def auto_notify_guest(request_id):
    """Send automatic notification to guest"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        # Get the request
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        if not guest_request:
            return jsonify({'error': 'Request not found'}), 404
        
        # Verify request belongs to user's property
        if guest_request.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        status = data['status']
        message = data.get('message', '')
        
        # In a real implementation, send email/SMS here
        # For now, just log the auto-notification
        
        log_entry = f"[{datetime.now().strftime('%Y-%m-%d %H:%M')}] AUTO-NOTIFICATION ({status}): Guest notified automatically"
        if guest_request.staff_notes:
            guest_request.staff_notes += f"\n{log_entry}"
        else:
            guest_request.staff_notes = log_entry
        
        db.session.commit()
        
        return jsonify({
            'message': 'Auto-notification sent successfully'
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Auto-notification error: {str(e)}")
        return jsonify({'error': 'Failed to send auto-notification'}), 500

@bp.route('/front-office/guest-requests/count', methods=['GET'])
def get_guest_requests_count():
    """Get count of pending guest requests"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Count pending requests
        pending_count = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.status.in_([RequestStatus.PENDING, RequestStatus.ACKNOWLEDGED])
        ).count()
        
        return jsonify({
            'pending_count': pending_count,
            'total_today': GuestRequest.query.join(Room).filter(
                Room.property_id == property_id,
                db.func.date(GuestRequest.created_at) == date.today()
            ).count()
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Request count error: {str(e)}")
        return jsonify({'error': 'Failed to get request count'}), 500

@bp.route('/front-office/guest-requests/<int:request_id>/status-check', methods=['GET'])
def check_request_status(request_id):
    """Check current status of a request"""
    try:
        user = get_authenticated_user()
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get the request
        guest_request = GuestRequest.query.filter_by(id=request_id).first()
        if not guest_request:
            return jsonify({'error': 'Request not found'}), 404
        
        # Verify request belongs to user's property
        if guest_request.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        return jsonify({
            'status': guest_request.status.value,
            'last_updated': guest_request.updated_at.isoformat() if guest_request.updated_at else guest_request.created_at.isoformat()
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Status check error: {str(e)}")
        return jsonify({'error': 'Failed to check status'}), 500
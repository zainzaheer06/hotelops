
from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestStatus
from app.models.room import Room, RoomStatus
from app.models.user import Guest
from app.api import bp
from app.services.notification_service import NotificationService
from datetime import datetime, date

@bp.route('/front-office/dashboard', methods=['GET'])
def get_front_office_dashboard():
    try:
        from flask import session
        user = None
        # Try JWT first
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        # If no JWT, try session
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Room availability
        total_rooms = Room.query.filter_by(property_id=property_id).count()
        available_rooms = Room.query.filter(
            Room.property_id == property_id,
            Room.status == RoomStatus.VACANT_CLEAN
        ).count()
        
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
            req_dict = req.to_dict()
            req_dict['guest'] = req.guest.to_dict()
            req_dict['room'] = req.room.to_dict()
            requests_data.append(req_dict)
        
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
            'date': today.isoformat()
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Front office dashboard error: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard data'}), 500

@bp.route('/front-office/rooms', methods=['GET'])
def get_room_status():
    try:
        from flask import session
        user = None
        # Try JWT first
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        # If no JWT, try session
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get property_id or use default (all rooms if no property filtering)
        property_id = getattr(user, 'property_id', None)
        
        if property_id:
            rooms = Room.query.filter_by(property_id=property_id).order_by(Room.floor, Room.number).all()
        else:
            rooms = Room.query.order_by(Room.floor, Room.number).all()
        
        rooms_data = []
        for room in rooms:
            room_dict = room.to_dict()
            
            # Add guest information if occupied
            if room.current_guest:
                guest_info = room.current_guest.to_dict()
                guest_info['user'] = room.current_guest.user.to_dict()
                room_dict['guest'] = guest_info
            
            # Add current assignment if any
            current_assignment = RoomAssignment.query.filter(
                RoomAssignment.room_id == room.id,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).first()
            
            if current_assignment:
                assignment_dict = current_assignment.to_dict()
                assignment_dict['staff'] = {
                    'name': f"{current_assignment.staff.user.first_name} {current_assignment.staff.user.last_name}",
                    'employee_id': current_assignment.staff.employee_id
                }
                room_dict['current_assignment'] = assignment_dict
            
            rooms_data.append(room_dict)
        
        return jsonify({'rooms': rooms_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Room status error: {str(e)}")
        return jsonify({'error': 'Failed to fetch room status'}), 500

@bp.route('/front-office/guest-requests', methods=['GET'])
def get_guest_requests_front_office():
    try:
        from flask import session
        user = None
        # Try JWT first
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        # If no JWT, try session
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get property_id or use default
        property_id = getattr(user, 'property_id', None)
        status = request.args.get('status')
        
        if property_id:
            query = GuestRequest.query.join(Room).filter(Room.property_id == property_id)
        else:
            query = GuestRequest.query.join(Room)
        
        if status:
            query = query.filter(GuestRequest.status == status)
        
        requests = query.order_by(GuestRequest.created_at.desc()).all()
        
        requests_data = []
        for req in requests:
            req_dict = req.to_dict()
            req_dict['guest'] = req.guest.to_dict()
            req_dict['guest']['user'] = req.guest.user.to_dict()
            req_dict['room'] = req.room.to_dict()
            
            if req.assignee:
                req_dict['assignee'] = {
                    'name': f"{req.assignee.first_name} {req.assignee.last_name}",
                    'role': req.assignee.role.value
                }
            
            requests_data.append(req_dict)
        
        return jsonify({'requests': requests_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Guest requests error: {str(e)}")
        return jsonify({'error': 'Failed to fetch guest requests'}), 500

@bp.route('/front-office/check-in', methods=['POST'])
def guest_check_in():
    try:
        from flask import session
        user = None
        # Try JWT first
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        # If no JWT, try session
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['guest_id', 'room_id']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        guest = Guest.query.get(data['guest_id'])
        room = Room.query.get(data['room_id'])
        
        if not guest or not room:
            return jsonify({'error': 'Guest or room not found'}), 404
        
        if room.status != RoomStatus.VACANT_CLEAN:
            return jsonify({'error': 'Room is not ready for check-in'}), 400
        
        # Update guest room assignment
        guest.room_id = room.id
        
        # Update room status
        room.status = RoomStatus.OCCUPIED_CLEAN
        
        db.session.commit()
        
        # Send welcome notification to guest
        NotificationService.notify_guest_checked_in(guest)
        
        # Emit real-time update
        socketio.emit('guest_checked_in', {
            'room_id': room.id,
            'guest_id': guest.id,
            'room_number': room.number
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Guest checked in successfully',
            'guest': guest.to_dict(),
            'room': room.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Check-in error: {str(e)}")
        return jsonify({'error': 'Failed to check in guest'}), 500

@bp.route('/front-office/check-out', methods=['POST'])
def guest_check_out():
    try:
        from flask import session
        user = None
        # Try JWT first
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        # If no JWT, try session
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        
        if not data or 'guest_id' not in data:
            return jsonify({'error': 'Guest ID required'}), 400
        
        guest = Guest.query.get(data['guest_id'])
        
        if not guest or not guest.room_id:
            return jsonify({'error': 'Guest or room not found'}), 404
        
        room = guest.room
        
        # Update room status
        room.status = RoomStatus.VACANT_DIRTY
        
        # Clear guest room assignment
        guest.room_id = None
        
        db.session.commit()
        
        # Notify housekeeping about dirty room
        NotificationService.notify_room_needs_cleaning(room)
        
        return jsonify({
            'message': 'Guest checked out successfully',
            'room': room.to_dict()
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error during check-out: {e}")
        return jsonify({'error': 'Check-out failed'}), 500

@bp.route('/front-office/today-activity', methods=['GET'])
def get_today_activity():
    """Get today's check-ins and check-outs"""
    try:
        from flask import session
        user = None
        # Try JWT first
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        # If no JWT, try session
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        today = date.today()
        
        # Get today's check-ins and check-outs
        # Note: This assumes you have a reservation or guest history system
        # For now, returning mock data structure
        
        return jsonify({
            'checkins': [],  # Add actual check-in data here
            'checkouts': [], # Add actual check-out data here
            'date': today.isoformat()
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting today activity: {e}")
        return jsonify({'error': 'Failed to fetch today activity'}), 500

@bp.route('/front-office/available-rooms', methods=['GET'])
def get_available_rooms():
    """Get available rooms for booking"""
    try:
        from flask import session
        user = None
        # Try JWT first
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        # If no JWT, try session
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.FRONT_OFFICE, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get property_id or use default
        property_id = getattr(user, 'property_id', None)
        
        if property_id:
            vacant_clean_rooms = Room.query.filter_by(
                property_id=property_id,
                status=RoomStatus.VACANT_CLEAN
            ).all()
            occupied_rooms = Room.query.filter_by(
                property_id=property_id,
                status=RoomStatus.OCCUPIED_CLEAN
            ).all()
        else:
            vacant_clean_rooms = Room.query.filter_by(status=RoomStatus.VACANT_CLEAN).all()
            occupied_rooms = Room.query.filter_by(status=RoomStatus.OCCUPIED_CLEAN).all()
        
        return jsonify({
            'vacant_clean_rooms': [room.to_dict() for room in vacant_clean_rooms],
            'occupied_rooms': [room.to_dict() for room in occupied_rooms],
            'total_available': len(vacant_clean_rooms)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting available rooms: {e}")
        return jsonify({'error': 'Failed to fetch available rooms'}), 500
        
        # Emit real-time update
        socketio.emit('guest_checked_out', {
            'room_id': room.id,
            'room_number': room.number,
            'guest_id': guest.id
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Guest checked out successfully',
            'room': room.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Check-out error: {str(e)}")
        return jsonify({'error': 'Failed to check out guest'}), 500

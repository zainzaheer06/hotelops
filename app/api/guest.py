
from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestType, RequestStatus
from app.models.room import Room
from app.api import bp
from app.services.notification_service import NotificationService
from app.services.work_order_service import WorkOrderService
from datetime import datetime

@bp.route('/guest/requests', methods=['POST'])
@jwt_required()
def create_guest_request():
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get guest profile - handle the relationship correctly
        from app.models.user import Guest
        guest = Guest.query.filter_by(user_id=user.id).first()
        if not guest:
            return jsonify({'error': 'Guest profile not found'}), 404
        
        data = request.get_json()
        required_fields = ['type', 'title', 'description']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        try:
            request_type = RequestType(data['type'])
        except ValueError:
            return jsonify({'error': 'Invalid request type'}), 400
        
        # Generate request number
        request_number = f"GR{datetime.now().strftime('%Y%m%d')}{GuestRequest.query.count() + 1:04d}"
        
        # Handle scheduled_time for bookings (taxi, spa, restaurant, etc.)
        scheduled_time = None
        if data.get('scheduled_time'):
            try:
                scheduled_time = datetime.fromisoformat(data['scheduled_time'].replace('Z', '+00:00'))
            except:
                scheduled_time = None
        
        guest_request = GuestRequest(
            request_number=request_number,
            guest_id=guest.id,
            room_id=guest.room_id,
            type=request_type,
            title=data['title'],
            description=data['description'],
            special_instructions=data.get('special_instructions'),
            requested_for=scheduled_time or (datetime.fromisoformat(data['requested_for']) if data.get('requested_for') else None)
        )
        
        db.session.add(guest_request)
        db.session.commit()
        
        # Auto-assign to appropriate department
        WorkOrderService.auto_assign_guest_request(guest_request)
        
        # Send notifications
        NotificationService.notify_guest_request_created(guest_request)
        
        # Emit real-time update
        socketio.emit('new_guest_request', guest_request.to_dict(), room=f"property_{guest.room.property_id}")
        
        return jsonify({
            'message': 'Request created successfully',
            'request': guest_request.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Guest request creation error: {str(e)}")
        return jsonify({'error': 'Failed to create request'}), 500

@bp.route('/guest/requests', methods=['GET'])
@jwt_required()
def get_guest_requests_guest():
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get guest profile - handle the relationship correctly
        from app.models.user import Guest
        guest = Guest.query.filter_by(user_id=user.id).first()
        if not guest:
            return jsonify({'error': 'Guest profile not found'}), 404
        
        requests = GuestRequest.query.filter_by(guest_id=guest.id).order_by(GuestRequest.created_at.desc()).all()
        
        return jsonify({
            'requests': [req.to_dict() for req in requests]
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Guest requests fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch requests'}), 500

@bp.route('/guest/requests/<int:request_id>/feedback', methods=['POST'])
@jwt_required()
def submit_feedback():
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get guest profile - handle the relationship correctly  
        from app.models.user import Guest
        guest = Guest.query.filter_by(user_id=user.id).first()
        if not guest:
            return jsonify({'error': 'Guest profile not found'}), 404
            
        request_obj = GuestRequest.query.filter_by(id=request_id, guest_id=guest.id).first()
        
        if not request_obj:
            return jsonify({'error': 'Request not found'}), 404
        
        if request_obj.status != RequestStatus.COMPLETED:
            return jsonify({'error': 'Can only rate completed requests'}), 400
        
        data = request.get_json()
        
        if not data or 'rating' not in data:
            return jsonify({'error': 'Rating required'}), 400
        
        rating = data['rating']
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        
        request_obj.guest_rating = rating
        request_obj.guest_feedback = data.get('feedback', '')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'request': request_obj.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Feedback submission error: {str(e)}")
        return jsonify({'error': 'Failed to submit feedback'}), 500

@bp.route('/guest/services', methods=['GET'])
@jwt_required()
def get_available_services():
    try:
        user_id = int(get_jwt_identity())
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        # Return available service types and their descriptions
        services = [
            {
                'type': RequestType.ROOM_SERVICE.value,
                'name': 'Room Service',
                'description': 'Food and beverage delivery to your room',
                'icon': 'room-service'
            },
            {
                'type': RequestType.HOUSEKEEPING.value,
                'name': 'Housekeeping',
                'description': 'Room cleaning, towels, amenities',
                'icon': 'housekeeping'
            },
            {
                'type': RequestType.MAINTENANCE.value,
                'name': 'Maintenance',
                'description': 'Technical issues, repairs',
                'icon': 'maintenance'
            },
            {
                'type': RequestType.CONCIERGE.value,
                'name': 'Concierge',
                'description': 'Local recommendations, bookings, assistance',
                'icon': 'concierge'
            },
            {
                'type': RequestType.RESTAURANT.value,
                'name': 'Restaurant',
                'description': 'Restaurant reservations',
                'icon': 'restaurant'
            },
            {
                'type': RequestType.SPA.value,
                'name': 'Spa & Wellness',
                'description': 'Spa treatments, gym access',
                'icon': 'spa'
            },
            {
                'type': RequestType.TRANSPORT.value,
                'name': 'Transportation',
                'description': 'Taxi, shuttle, car rental',
                'icon': 'transport'
            }
        ]
        
        return jsonify({'services': services}), 200
        
    except Exception as e:
        current_app.logger.error(f"Services fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch services'}), 500

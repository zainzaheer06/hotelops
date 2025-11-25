
from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models.user import User, UserRole
from app.models.room import Room, RoomAssignment, RoomStatus, RoomStatusHistory
from app.models.work_order import WorkOrder
from app.api import bp
from app.services.notification_service import NotificationService
from app.services.room_service import RoomService
from datetime import datetime

@bp.route('/housekeeping/assignments', methods=['GET'])
@jwt_required()
def get_room_assignments():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_STAFF, UserRole.HOUSEKEEPING_SUPERVISOR]:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get staff profile - handle the relationship correctly
        from app.models.user import Staff
        staff = Staff.query.filter_by(user_id=user.id).first()
        if not staff:
            return jsonify({'error': 'Staff profile not found'}), 404
        
        # Get today's assignments
        today = datetime.now().date()
        assignments = RoomAssignment.query.filter(
            RoomAssignment.staff_id == staff.id,
            db.func.date(RoomAssignment.assigned_at) == today,
            RoomAssignment.status.in_(['assigned', 'in_progress'])
        ).join(Room).all()
        
        assignments_data = []
        for assignment in assignments:
            assignment_dict = assignment.to_dict()
            assignment_dict['room'] = assignment.room.to_dict()
            
            # Add guest information if room is occupied
            if assignment.room.current_guest:
                guest_info = assignment.room.current_guest.to_dict()
                guest_info['user'] = assignment.room.current_guest.user.to_dict()
                assignment_dict['guest'] = guest_info
            
            assignments_data.append(assignment_dict)
        
        return jsonify({'assignments': assignments_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Room assignments fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch assignments'}), 500

@bp.route('/housekeeping/assignments/<int:assignment_id>/start', methods=['POST'])
@jwt_required()
def start_room_cleaning():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.HOUSEKEEPING_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get staff profile - handle the relationship correctly
        from app.models.user import Staff
        staff = Staff.query.filter_by(user_id=user.id).first()
        if not staff:
            return jsonify({'error': 'Staff profile not found'}), 404
            
        assignment = RoomAssignment.query.filter_by(
            id=assignment_id, 
            staff_id=staff.id
        ).first()
        
        if not assignment:
            return jsonify({'error': 'Assignment not found'}), 404
        
        if assignment.status != 'assigned':
            return jsonify({'error': 'Assignment already started or completed'}), 400
        
        # Update assignment status
        assignment.status = 'in_progress'
        assignment.started_at = datetime.utcnow()
        
        # Update room status
        room = assignment.room
        previous_status = room.status
        room.status = RoomStatus.CLEANING_IN_PROGRESS
        
        # Record status change
        status_history = RoomStatusHistory(
            room_id=room.id,
            previous_status=previous_status,
            new_status=room.status,
            changed_by=user_id,
            reason='Cleaning started'
        )
        
        db.session.add(status_history)
        db.session.commit()
        
        # Notify supervisors
        NotificationService.notify_room_cleaning_started(assignment)
        
        # Emit real-time update
        socketio.emit('room_status_updated', {
            'room_id': room.id,
            'status': room.status.value,
            'assignment_id': assignment.id
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Room cleaning started',
            'assignment': assignment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Start cleaning error: {str(e)}")
        return jsonify({'error': 'Failed to start cleaning'}), 500

@bp.route('/housekeeping/assignments/<int:assignment_id>/complete', methods=['POST'])
@jwt_required()
def complete_room_cleaning():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.HOUSEKEEPING_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get staff profile - handle the relationship correctly
        from app.models.user import Staff
        staff = Staff.query.filter_by(user_id=user.id).first()
        if not staff:
            return jsonify({'error': 'Staff profile not found'}), 404
            
        assignment = RoomAssignment.query.filter_by(
            id=assignment_id, 
            staff_id=staff.id
        ).first()
        
        if not assignment:
            return jsonify({'error': 'Assignment not found'}), 404
        
        if assignment.status != 'in_progress':
            return jsonify({'error': 'Assignment not in progress'}), 400
        
        data = request.get_json() or {}
        
        # Update assignment
        assignment.status = 'completed'
        assignment.completed_at = datetime.utcnow()
        assignment.notes = data.get('notes', '')
        
        # Calculate actual duration
        if assignment.started_at:
            duration = (assignment.completed_at - assignment.started_at).total_seconds() / 60
            assignment.actual_duration = int(duration)
        
        # Update room status
        room = assignment.room
        previous_status = room.status
        room.status = RoomStatus.VACANT_CLEAN
        room.last_cleaned = datetime.utcnow()
        
        # Record status change
        status_history = RoomStatusHistory(
            room_id=room.id,
            previous_status=previous_status,
            new_status=room.status,
            changed_by=user_id,
            reason='Cleaning completed'
        )
        
        db.session.add(status_history)
        db.session.commit()
        
        # Notify front office and supervisors
        NotificationService.notify_room_ready(room)
        
        # Emit real-time update
        socketio.emit('room_ready', {
            'room_id': room.id,
            'room_number': room.number,
            'assignment_id': assignment.id,
            'completed_by': user.first_name + ' ' + user.last_name
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Room cleaning completed',
            'assignment': assignment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Complete cleaning error: {str(e)}")
        return jsonify({'error': 'Failed to complete cleaning'}), 500

@bp.route('/housekeeping/work-orders', methods=['POST'])
@jwt_required()
def create_maintenance_work_order():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_STAFF, UserRole.HOUSEKEEPING_SUPERVISOR]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['room_id', 'title', 'description']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        room = Room.query.get(data['room_id'])
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        # Generate ticket number
        ticket_number = f"WO{datetime.now().strftime('%Y%m%d')}{WorkOrder.query.count() + 1:04d}"
        
        work_order = WorkOrder(
            ticket_number=ticket_number,
            type='maintenance',
            priority=data.get('priority', 'medium'),
            title=data['title'],
            description=data['description'],
            property_id=room.property_id,
            room_id=room.id,
            created_by=user_id,
            photos=data.get('photos', [])
        )
        
        db.session.add(work_order)
        db.session.commit()
        
        # Auto-assign to maintenance team
        WorkOrderService.auto_assign_maintenance_work_order(work_order)
        
        # Send notifications
        NotificationService.notify_maintenance_work_order_created(work_order)
        
        return jsonify({
            'message': 'Work order created successfully',
            'work_order': work_order.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Work order creation error: {str(e)}")
        return jsonify({'error': 'Failed to create work order'}), 500

@bp.route('/housekeeping/inventory/usage', methods=['POST'])
@jwt_required()
def record_inventory_usage():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.HOUSEKEEPING_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['room_id', 'items']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Here you would record inventory usage
        # For now, just return success
        
        return jsonify({'message': 'Inventory usage recorded'}), 200
        
    except Exception as e:
        current_app.logger.error(f"Inventory usage error: {str(e)}")
        return jsonify({'error': 'Failed to record inventory usage'}), 500

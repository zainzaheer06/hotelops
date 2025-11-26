from flask import request, jsonify, current_app, session
from app import db
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestStatus
from app.models.room import Room
from app.api import bp
from datetime import datetime, date

def get_authenticated_user():
    """Helper function to get authenticated user from session"""
    user = None
    
    # Try JWT first
    try:
        from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
        verify_jwt_in_request(optional=True)
        user_id = get_jwt_identity()
        if user_id:
            user = User.query.get(int(user_id))
    except Exception:
        pass
    
    # If no JWT, try session
    if not user:
        user_id = session.get('user_id')
        if user_id:
            user = User.query.get(user_id)
    
    return user

@bp.route('/staff/tasks', methods=['GET'])
def get_staff_tasks():
    """Get tasks assigned to staff member (from assigned guest requests)"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Check if user is staff
        staff_roles = [
            UserRole.HOUSEKEEPING_STAFF,
            UserRole.HOUSEKEEPING_SUPERVISOR,
            UserRole.MAINTENANCE_STAFF,
            UserRole.MAINTENANCE_SUPERVISOR,
            UserRole.FRONT_OFFICE,
            UserRole.MANAGER
        ]
        
        if user.role not in staff_roles:
            return jsonify({'error': 'Access denied'}), 403
        
        # Get requests assigned to this staff member
        assigned_requests = GuestRequest.query.filter_by(assigned_to=user.id).order_by(GuestRequest.created_at.desc()).all()
        
        # Convert requests to tasks format
        tasks = []
        for req in assigned_requests:
            try:
                task = {
                    'id': req.id,
                    'title': req.title,
                    'description': req.description,
                    'type': req.type.value if hasattr(req.type, 'value') else str(req.type),
                    'status': req.status.value if hasattr(req.status, 'value') else str(req.status),
                    'priority': req.priority if hasattr(req, 'priority') else 'normal',
                    'created_at': req.created_at.isoformat() if req.created_at else None,
                    'room': {
                        'id': req.room.id,
                        'number': req.room.number
                    } if req.room else None,
                    'guest': {
                        'name': f"{req.guest.user.first_name} {req.guest.user.last_name}" if req.guest and req.guest.user else 'Unknown'
                    } if req.guest else None,
                    'notes': req.staff_notes if hasattr(req, 'staff_notes') else None
                }
                tasks.append(task)
            except Exception as e:
                current_app.logger.error(f"Error processing task {req.id}: {str(e)}")
                continue
        
        return jsonify({
            'tasks': tasks,
            'count': len(tasks)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Get staff tasks error: {str(e)}")
        return jsonify({'error': 'Failed to fetch tasks'}), 500

@bp.route('/staff/requests', methods=['GET'])
def get_staff_requests():
    """Get guest requests for staff member"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Check if user is staff
        staff_roles = [
            UserRole.HOUSEKEEPING_STAFF,
            UserRole.HOUSEKEEPING_SUPERVISOR,
            UserRole.MAINTENANCE_STAFF,
            UserRole.MAINTENANCE_SUPERVISOR,
            UserRole.FRONT_OFFICE,
            UserRole.MANAGER
        ]
        
        if user.role not in staff_roles:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Get requests based on role
        query = GuestRequest.query.join(Room).filter(Room.property_id == property_id)
        
        # Filter by request type based on staff role
        if user.role == UserRole.HOUSEKEEPING_STAFF or user.role == UserRole.HOUSEKEEPING_SUPERVISOR:
            query = query.filter(GuestRequest.type == 'housekeeping')
        elif user.role == UserRole.MAINTENANCE_STAFF or user.role == UserRole.MAINTENANCE_SUPERVISOR:
            query = query.filter(GuestRequest.type == 'maintenance')
        # Front office and managers see all requests
        
        # Get status filter from query params
        status_filter = request.args.get('status')
        if status_filter:
            query = query.filter(GuestRequest.status == status_filter)
        
        requests = query.order_by(GuestRequest.created_at.desc()).limit(100).all()
        
        requests_data = []
        for req in requests:
            try:
                req_dict = req.to_dict()
                req_dict['guest'] = req.guest.to_dict() if req.guest else {}
                req_dict['room'] = req.room.to_dict() if req.room else {}
                if req.assigned_to:
                    req_dict['assigned_to'] = {
                        'id': req.assigned_to.id,
                        'name': f"{req.assigned_to.first_name} {req.assigned_to.last_name}"
                    }
                requests_data.append(req_dict)
            except Exception as e:
                current_app.logger.error(f"Error processing request {req.id}: {str(e)}")
                continue
        
        return jsonify({
            'requests': requests_data,
            'count': len(requests_data)
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Get staff requests error: {str(e)}")
        return jsonify({'error': 'Failed to fetch requests'}), 500

@bp.route('/staff/stats', methods=['GET'])
def get_staff_stats():
    """Get statistics for staff member"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Check if user is staff
        staff_roles = [
            UserRole.HOUSEKEEPING_STAFF,
            UserRole.HOUSEKEEPING_SUPERVISOR,
            UserRole.MAINTENANCE_STAFF,
            UserRole.MAINTENANCE_SUPERVISOR,
            UserRole.FRONT_OFFICE,
            UserRole.MANAGER
        ]
        
        if user.role not in staff_roles:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Get request counts
        query = GuestRequest.query.join(Room).filter(Room.property_id == property_id)
        
        # Filter by role
        if user.role == UserRole.HOUSEKEEPING_STAFF or user.role == UserRole.HOUSEKEEPING_SUPERVISOR:
            query = query.filter(GuestRequest.type == 'housekeeping')
        elif user.role == UserRole.MAINTENANCE_STAFF or user.role == UserRole.MAINTENANCE_SUPERVISOR:
            query = query.filter(GuestRequest.type == 'maintenance')
        
        # Count tasks (assigned requests)
        my_tasks = GuestRequest.query.filter_by(assigned_to=user.id)
        
        pending_tasks = my_tasks.filter(GuestRequest.status == RequestStatus.PENDING).count()
        in_progress_tasks = my_tasks.filter(GuestRequest.status == RequestStatus.IN_PROGRESS).count()
        completed_today = my_tasks.filter(
            GuestRequest.status == RequestStatus.COMPLETED,
            db.func.date(GuestRequest.created_at) == today
        ).count()
        
        stats = {
            'pending_tasks': pending_tasks,
            'in_progress_tasks': in_progress_tasks,
            'completed_today': completed_today,
            'pending_requests': 0,  # Not used anymore
            'in_progress_requests': 0  # Not used anymore
        }
        
        return jsonify(stats), 200
        
    except Exception as e:
        current_app.logger.error(f"Get staff stats error: {str(e)}")
        return jsonify({'error': 'Failed to fetch stats'}), 500

@bp.route('/staff/requests/<int:request_id>', methods=['GET'])
def get_staff_request_detail(request_id):
    """Get detailed information about a specific request"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        request_obj = GuestRequest.query.get(request_id)
        
        if not request_obj:
            return jsonify({'error': 'Request not found'}), 404
        
        # Check if request belongs to user's property
        if request_obj.room.property_id != user.property_id:
            return jsonify({'error': 'Access denied'}), 403
        
        request_data = request_obj.to_dict()
        request_data['guest'] = request_obj.guest.to_dict() if request_obj.guest else {}
        request_data['room'] = request_obj.room.to_dict() if request_obj.room else {}
        if request_obj.assigned_to:
            request_data['assigned_to'] = {
                'id': request_obj.assigned_to.id,
                'name': f"{request_obj.assigned_to.first_name} {request_obj.assigned_to.last_name}"
            }
        
        return jsonify({'request': request_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Get request detail error: {str(e)}")
        return jsonify({'error': 'Failed to fetch request details'}), 500

@bp.route('/staff/requests/<int:request_id>/acknowledge', methods=['POST'])
def acknowledge_request(request_id):
    """Acknowledge a guest request"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        request_obj = GuestRequest.query.get(request_id)
        
        if not request_obj:
            return jsonify({'error': 'Request not found'}), 404
        
        # Update status
        request_obj.status = RequestStatus.ACKNOWLEDGED
        request_obj.assigned_to = user.id
        
        db.session.commit()
        
        return jsonify({
            'message': 'Request acknowledged',
            'request': request_obj.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Acknowledge request error: {str(e)}")
        return jsonify({'error': 'Failed to acknowledge request'}), 500

@bp.route('/staff/requests/<int:request_id>/status', methods=['POST'])
def update_request_status(request_id):
    """Update request status"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        request_obj = GuestRequest.query.get(request_id)
        
        if not request_obj:
            return jsonify({'error': 'Request not found'}), 404
        
        # Update status
        new_status = data['status']
        if new_status == 'in_progress':
            request_obj.status = RequestStatus.IN_PROGRESS
        elif new_status == 'completed':
            request_obj.status = RequestStatus.COMPLETED
        elif new_status == 'cancelled':
            request_obj.status = RequestStatus.CANCELLED
        
        if data.get('notes'):
            request_obj.staff_notes = data['notes']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Request status updated',
            'request': request_obj.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Update request status error: {str(e)}")
        return jsonify({'error': 'Failed to update request status'}), 500

@bp.route('/staff/requests/<int:request_id>/complete', methods=['POST'])
def complete_request(request_id):
    """Complete a guest request"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        data = request.get_json() or {}
        
        request_obj = GuestRequest.query.get(request_id)
        
        if not request_obj:
            return jsonify({'error': 'Request not found'}), 404
        
        # Update status
        request_obj.status = RequestStatus.COMPLETED
        if data.get('notes'):
            request_obj.staff_notes = data['notes']
        
        db.session.commit()
        
        return jsonify({
            'message': 'Request completed',
            'request': request_obj.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Complete request error: {str(e)}")
        return jsonify({'error': 'Failed to complete request'}), 500

@bp.route('/staff/tasks/<int:task_id>', methods=['GET'])
def get_staff_task_detail(task_id):
    """Get detailed information about a specific task"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Task is actually a guest request
        request_obj = GuestRequest.query.get(task_id)
        
        if not request_obj:
            return jsonify({'error': 'Task not found'}), 404
        
        # Check if task is assigned to this user
        if request_obj.assigned_to != user.id:
            return jsonify({'error': 'Access denied'}), 403
        
        task = {
            'id': request_obj.id,
            'title': request_obj.title,
            'description': request_obj.description,
            'type': request_obj.type.value if hasattr(request_obj.type, 'value') else str(request_obj.type),
            'status': request_obj.status.value if hasattr(request_obj.status, 'value') else str(request_obj.status),
            'priority': request_obj.priority if hasattr(request_obj, 'priority') else 'normal',
            'created_at': request_obj.created_at.isoformat() if request_obj.created_at else None,
            'room': request_obj.room.to_dict() if request_obj.room else None,
            'guest': request_obj.guest.to_dict() if request_obj.guest else None,
            'notes': request_obj.staff_notes if hasattr(request_obj, 'staff_notes') else None
        }
        
        return jsonify({'task': task}), 200
        
    except Exception as e:
        current_app.logger.error(f"Get task detail error: {str(e)}")
        return jsonify({'error': 'Failed to fetch task details'}), 500

@bp.route('/staff/tasks/<int:task_id>/start', methods=['POST'])
def start_task(task_id):
    """Start working on a task"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        request_obj = GuestRequest.query.get(task_id)
        
        if not request_obj:
            return jsonify({'error': 'Task not found'}), 404
        
        if request_obj.assigned_to != user.id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Update status to in_progress
        request_obj.status = RequestStatus.IN_PROGRESS
        db.session.commit()
        
        # Emit socket event
        from app import socketio
        socketio.emit('task_updated', {
            'task_id': task_id,
            'status': 'in_progress',
            'staff_name': f"{user.first_name} {user.last_name}"
        }, room=f'property_{user.property_id}')
        
        # Notify guest
        socketio.emit('request_updated', {
            'request_id': task_id,
            'status': 'in_progress',
            'message': 'Staff is working on your request'
        }, room=f'user_{request_obj.guest.user_id}')
        
        return jsonify({
            'message': 'Task started',
            'task': {'id': task_id, 'status': 'in_progress'}
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Start task error: {str(e)}")
        return jsonify({'error': 'Failed to start task'}), 500

@bp.route('/staff/tasks/<int:task_id>/complete', methods=['POST'])
def complete_task(task_id):
    """Complete a task"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        data = request.get_json() or {}
        
        request_obj = GuestRequest.query.get(task_id)
        
        if not request_obj:
            return jsonify({'error': 'Task not found'}), 404
        
        if request_obj.assigned_to != user.id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Update status to completed
        request_obj.status = RequestStatus.COMPLETED
        if data.get('notes'):
            request_obj.staff_notes = data['notes']
        
        db.session.commit()
        
        # Emit socket events
        from app import socketio
        socketio.emit('task_updated', {
            'task_id': task_id,
            'status': 'completed',
            'staff_name': f"{user.first_name} {user.last_name}"
        }, room=f'property_{user.property_id}')
        
        # Notify guest
        socketio.emit('request_completed', {
            'request_id': task_id,
            'status': 'completed',
            'message': 'Your request has been completed!',
            'title': request_obj.title
        }, room=f'user_{request_obj.guest.user_id}')
        
        return jsonify({
            'message': 'Task completed',
            'task': {'id': task_id, 'status': 'completed'}
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Complete task error: {str(e)}")
        return jsonify({'error': 'Failed to complete task'}), 500

@bp.route('/staff/tasks/<int:task_id>/status', methods=['POST'])
def update_task_status(task_id):
    """Update task status"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        data = request.get_json()
        if not data or 'status' not in data:
            return jsonify({'error': 'Status is required'}), 400
        
        request_obj = GuestRequest.query.get(task_id)
        
        if not request_obj:
            return jsonify({'error': 'Task not found'}), 404
        
        if request_obj.assigned_to != user.id:
            return jsonify({'error': 'Access denied'}), 403
        
        # Update status
        new_status = data['status']
        if new_status == 'in_progress':
            request_obj.status = RequestStatus.IN_PROGRESS
        elif new_status == 'completed':
            request_obj.status = RequestStatus.COMPLETED
        elif new_status == 'pending':
            request_obj.status = RequestStatus.PENDING
        
        if data.get('notes'):
            request_obj.staff_notes = data['notes']
        
        db.session.commit()
        
        # Emit socket events
        from app import socketio
        socketio.emit('task_updated', {
            'task_id': task_id,
            'status': new_status,
            'staff_name': f"{user.first_name} {user.last_name}"
        }, room=f'property_{user.property_id}')
        
        # Notify guest
        status_messages = {
            'in_progress': 'Staff is working on your request',
            'completed': 'Your request has been completed!',
            'pending': 'Your request is pending'
        }
        
        socketio.emit('request_updated', {
            'request_id': task_id,
            'status': new_status,
            'message': status_messages.get(new_status, 'Request status updated')
        }, room=f'user_{request_obj.guest.user_id}')
        
        return jsonify({
            'message': 'Task status updated',
            'task': {'id': task_id, 'status': new_status}
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Update task status error: {str(e)}")
        return jsonify({'error': 'Failed to update task status'}), 500

@bp.route('/staff/profile', methods=['GET'])
def get_staff_profile():
    """Get staff profile"""
    try:
        user = get_authenticated_user()
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        return jsonify(user.to_dict()), 200
        
    except Exception as e:
        current_app.logger.error(f"Get staff profile error: {str(e)}")
        return jsonify({'error': 'Failed to fetch profile'}), 500

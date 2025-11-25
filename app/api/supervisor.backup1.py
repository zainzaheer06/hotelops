# Replace your supervisor API routes with these fixed versions

from flask import request, jsonify, current_app, render_template, session
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User, UserRole
from app.models.room import Room, RoomAssignment, RoomStatus
from app.models.work_order import WorkOrder, WorkOrderStatus
from app.api import bp
from datetime import datetime, date

# Fix 1: Remove duplicate route decorators and fix staff endpoint
@bp.route('/supervisor/dashboard', methods=['GET'])
def get_supervisor_dashboard():
    """Get supervisor dashboard data"""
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
        
        # Basic dashboard data
        dashboard_data = {
            'room_summary': {
                'dirty': Room.query.filter_by(status='dirty').count(),
                'clean': Room.query.filter_by(status='clean').count(),
                'occupied': Room.query.filter_by(status='occupied').count(),
                'out_of_order': Room.query.filter_by(status='out_of_order').count()
            },
            'work_order_summary': {
                'pending': WorkOrder.query.filter_by(status='pending').count(),
                'in_progress': WorkOrder.query.filter_by(status='in_progress').count(),
                'completed': WorkOrder.query.filter_by(status='completed').count()
            },
            'staff_performance': [],
            'date': date.today().isoformat()
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Supervisor dashboard error: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard data'}), 500

@bp.route('/notifications', methods=['GET'])
def get_notifications():
    """Get notifications for the current user"""
    try:
        return jsonify({
            'notifications': [],
            'unread_count': 0,
            'total': 0,
            'status': 'success'
        })
    except Exception as e:
        current_app.logger.error(f"Error getting notifications: {e}")
        return jsonify({'error': 'Failed to fetch notifications'}), 500

@bp.route('/supervisor/rooms/unassigned', methods=['GET'])
def get_unassigned_rooms():
    """Get unassigned rooms for supervisor"""
    try:
        # Get rooms that need cleaning/maintenance
        unassigned_rooms = Room.query.filter_by(status='dirty').all()
        
        rooms_data = []
        for room in unassigned_rooms:
            rooms_data.append({
                'id': room.id,
                'number': room.number,
                'floor': room.floor,
                'room_type': room.room_type,
                'status': room.status,
                'priority': 'normal',  # You can add priority logic
                'estimated_duration': 30  # Default duration in minutes
            })
        
        return jsonify({
            'rooms': rooms_data,
            'total': len(rooms_data)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting unassigned rooms: {e}")
        return jsonify({'error': 'Failed to fetch unassigned rooms'}), 500

@bp.route('/supervisor/staff', methods=['GET'])
def get_supervisor_staff():
    """Get staff members for supervisor assignment - FIXED VERSION"""
    try:
        # Get housekeeping and maintenance staff
        staff_users = User.query.filter(
            User.role.in_([UserRole.HOUSEKEEPING_STAFF, UserRole.MAINTENANCE_STAFF])
        ).filter_by(is_active=True).all()
        
        staff_data = []
        for user in staff_users:
            # Ensure we have proper name handling
            first_name = user.first_name or ''
            last_name = user.last_name or ''
            full_name = f"{first_name} {last_name}".strip()
            
            # If no name, use email prefix
            if not full_name:
                full_name = user.email.split('@')[0] if user.email else f"User {user.id}"
            
            # Get role as string
            role_str = user.role.value if hasattr(user.role, 'value') else str(user.role)
            
            staff_data.append({
                'id': user.id,
                'name': full_name,
                'role': role_str.replace('_', ' ').title(),  # Format role nicely
                'email': user.email,
                'is_available': True,  # You can add availability logic later
                'phone': user.phone or '',
                'current_assignments': 0  # Calculate this if needed
            })
        
        return jsonify({
            'staff': staff_data,
            'total': len(staff_data)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting staff: {e}")
        return jsonify({'error': 'Failed to fetch staff'}), 500

@bp.route('/supervisor/assignments/today', methods=['GET'])
def get_todays_assignments():
    """Get today's room assignments"""
    try:
        today = datetime.utcnow().date()
        
        # Get work orders for today (since you're using WorkOrder for assignments)
        assignments = WorkOrder.query.filter(
            db.func.date(WorkOrder.created_at) == today
        ).all()

        assignments_data = []
        for assignment in assignments:
            # Get staff user info
            staff_user = User.query.get(assignment.assigned_to) if assignment.assigned_to else None
            room = Room.query.get(assignment.room_id) if assignment.room_id else None
            
            # Format staff name properly
            staff_name = 'Unassigned'
            if staff_user:
                first_name = staff_user.first_name or ''
                last_name = staff_user.last_name or ''
                staff_name = f"{first_name} {last_name}".strip()
                if not staff_name:
                    staff_name = staff_user.email.split('@')[0] if staff_user.email else f"User {staff_user.id}"

            assignments_data.append({
                'id': assignment.id,
                'staff_id': assignment.assigned_to,
                'staff_name': staff_name,
                'room_id': assignment.room_id,
                'room_number': room.number if room else 'Unknown',
                'status': assignment.status,
                'assigned_at': assignment.created_at.isoformat() if assignment.created_at else None,
                'estimated_duration': 30,
                'notes': assignment.description or '',
                'priority': assignment.priority or 'normal'
            })

        return jsonify({
            'assignments': assignments_data,
            'total': len(assignments_data)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting assignments: {e}")
        return jsonify({'error': 'Failed to fetch assignments'}), 500

@bp.route('/supervisor/assign-rooms', methods=['POST'])
def assign_rooms_to_staff():
    """Assign rooms to staff members"""
    try:
        data = request.get_json()
        assignments = data.get('assignments', [])
        
        if not assignments:
            return jsonify({'error': 'No assignments provided'}), 400
        
        created_assignments = []
        
        for assignment_data in assignments:
            room_id = assignment_data.get('room_id')
            staff_id = assignment_data.get('staff_id')
            priority = assignment_data.get('priority', 'normal')
            notes = assignment_data.get('notes', '')
            
            if not room_id or not staff_id:
                continue
            
            # Get room info for the title
            room = Room.query.get(room_id)
            room_number = room.number if room else str(room_id)
            
            # Create work order for the assignment
            work_order = WorkOrder(
                title=f"Clean Room {room_number}",
                description=notes or "Room cleaning assignment",
                room_id=room_id,
                assigned_to=staff_id,
                status='pending',
                priority=priority,
                type='cleaning',
                created_by=1,  # Get from session/JWT if available
                created_at=datetime.utcnow()
            )
            
            db.session.add(work_order)
            created_assignments.append({
                'room_id': room_id,
                'staff_id': staff_id,
                'work_order_id': work_order.id
            })
        
        db.session.commit()
        
        return jsonify({
            'message': f'Successfully assigned {len(created_assignments)} rooms',
            'assignments': created_assignments
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error assigning rooms: {e}")
        return jsonify({'error': 'Failed to assign rooms'}), 500

@bp.route('/supervisor/auto-assign', methods=['POST'])
def auto_assign_rooms():
    """Automatically assign rooms to available staff"""
    try:
        # Get unassigned rooms
        unassigned_rooms = Room.query.filter_by(status='dirty').all()
        
        # Get available staff
        available_staff = User.query.filter(
            User.role == UserRole.HOUSEKEEPING_STAFF
        ).filter_by(is_active=True).all()
        
        if not available_staff:
            return jsonify({'error': 'No available staff for assignment'}), 400
        
        assignments_created = 0
        staff_index = 0
        
        for room in unassigned_rooms:
            # Round-robin assignment
            staff_member = available_staff[staff_index % len(available_staff)]
            
            # Create work order
            work_order = WorkOrder(
                title=f"Clean Room {room.number}",
                description="Auto-assigned room cleaning",
                room_id=room.id,
                assigned_to=staff_member.id,
                status='pending',
                priority='normal',
                type='cleaning',
                created_by=1,  # Get from session/JWT
                created_at=datetime.utcnow()
            )
            
            db.session.add(work_order)
            assignments_created += 1
            staff_index += 1
        
        db.session.commit()
        
        return jsonify({
            'message': f'Auto-assigned {assignments_created} rooms',
            'assigned_count': assignments_created
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error in auto-assign: {e}")
        return jsonify({'error': 'Failed to auto-assign rooms'}), 500

# Test endpoint to create sample data for testing
@bp.route('/supervisor/create-sample-data', methods=['POST'])
def create_sample_data():
    """Create sample data for testing"""
    try:
        # Create sample rooms if they don't exist
        if Room.query.count() == 0:
            sample_rooms = [
                Room(number='101', floor=1, room_type='Standard', status='dirty'),
                Room(number='102', floor=1, room_type='Standard', status='dirty'),
                Room(number='103', floor=1, room_type='Standard', status='dirty'),
                Room(number='201', floor=2, room_type='Deluxe', status='dirty'),
                Room(number='202', floor=2, room_type='Deluxe', status='clean'),
                Room(number='203', floor=2, room_type='Deluxe', status='dirty'),
                Room(number='301', floor=3, room_type='Suite', status='dirty'),
                Room(number='302', floor=3, room_type='Suite', status='clean'),
                Room(number='303', floor=3, room_type='Suite', status='dirty'),
            ]
            for room in sample_rooms:
                db.session.add(room)
        
        # Create sample staff if they don't exist
        existing_staff = User.query.filter_by(role=UserRole.HOUSEKEEPING_STAFF).count()
        if existing_staff < 3:
            sample_staff = [
                User(
                    email='alice.johnson@hotel.com',
                    first_name='Alice',
                    last_name='Johnson',
                    role=UserRole.HOUSEKEEPING_STAFF,
                    is_active=True
                ),
                User(
                    email='bob.smith@hotel.com',
                    first_name='Bob',
                    last_name='Smith',
                    role=UserRole.HOUSEKEEPING_STAFF,
                    is_active=True
                ),
                User(
                    email='carol.williams@hotel.com',
                    first_name='Carol',
                    last_name='Williams',
                    role=UserRole.HOUSEKEEPING_STAFF,
                    is_active=True
                ),
                User(
                    email='david.brown@hotel.com',
                    first_name='David',
                    last_name='Brown',
                    role=UserRole.MAINTENANCE_STAFF,
                    is_active=True
                )
            ]
            for staff in sample_staff:
                staff.set_password('password123')
                db.session.add(staff)
        
        db.session.commit()
        
        return jsonify({'message': 'Sample data created successfully'})
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error creating sample data: {e}")
        return jsonify({'error': 'Failed to create sample data'}), 500
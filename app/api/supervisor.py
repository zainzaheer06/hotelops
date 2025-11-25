
from flask import request, jsonify, current_app, render_template, session
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User, UserRole, Staff
from app.models.room import RoomAssignment
from app.models.room import Room, RoomAssignment, RoomStatus
from app.models.work_order import WorkOrder, WorkOrderStatus
from app.api import bp
from app.services.notification_service import NotificationService
from app.services.room_service import RoomService
from app.services.analytics_service import AnalyticsService
from datetime import datetime, date
from functools import wraps
from datetime import datetime, date, time, timedelta  # Add timedelta here


def require_session_auth(roles=None):
    """Decorator to require session-based authentication"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = session.get('user_id')
            if not user_id:
                return jsonify({'error': 'Authentication required'}), 401
            
            user = User.query.get(user_id)
            if not user:
                return jsonify({'error': 'User not found'}), 401
            
            if roles and user.role not in roles:
                return jsonify({'error': 'Access denied'}), 403
            
            # Pass user as first argument
            return f(user, *args, **kwargs)
        return decorated_function
    return decorator

@bp.route('/supervisor/dashboard', methods=['GET'])
def get_supervisor_dashboard():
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
        
        # Room status summary
        room_stats = db.session.query(
            Room.status,
            db.func.count(Room.id).label('count')
        ).filter_by(property_id=property_id).group_by(Room.status).all()
        
        room_summary = {status.value: 0 for status in RoomStatus}
        for stat in room_stats:
            room_summary[stat.status.value] = stat.count
        
        # Staff performance today
        staff_performance = db.session.query(
            Staff.id,
            User.first_name,
            User.last_name,
            db.func.count(RoomAssignment.id).label('rooms_assigned'),
            db.func.count(
                db.case((RoomAssignment.status == 'completed', 1))
            ).label('rooms_completed'),
            db.func.avg(RoomAssignment.actual_duration).label('avg_duration')
        ).join(User).join(RoomAssignment).filter(
            Staff.user_id.in_(
                db.session.query(User.id).filter_by(property_id=property_id)
            ),
            db.func.date(RoomAssignment.assigned_at) == today
        ).group_by(Staff.id, User.first_name, User.last_name).all()
        
        # Work orders summary
        work_order_stats = db.session.query(
            WorkOrder.status,
            db.func.count(WorkOrder.id).label('count')
        ).filter_by(property_id=property_id).filter(
            db.func.date(WorkOrder.created_at) == today
        ).group_by(WorkOrder.status).all()
        
        work_order_summary = {status.value: 0 for status in WorkOrderStatus}
        for stat in work_order_stats:
            work_order_summary[stat.status.value] = stat.count
        
        dashboard_data = {
            'room_summary': room_summary,
            'staff_performance': [
                {
                    'staff_id': perf.id,
                    'name': f"{perf.first_name} {perf.last_name}",
                    'rooms_assigned': perf.rooms_assigned,
                    'rooms_completed': perf.rooms_completed,
                    'completion_rate': round((perf.rooms_completed / perf.rooms_assigned * 100) if perf.rooms_assigned > 0 else 0, 1),
                    'avg_duration': round(float(perf.avg_duration), 1) if perf.avg_duration else 0
                }
                for perf in staff_performance
            ],
            'work_order_summary': work_order_summary,
            'date': today.isoformat()
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Supervisor dashboard error: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard data'}), 500

@bp.route('/supervisor/notifications', methods=['GET'])
def get_supervisor_notifications():
    """Get notifications for supervisor users - SUPERVISOR SPECIFIC"""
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
        
        if not user:
            return jsonify({'error': 'Authentication required'}), 401
        
        # Return supervisor-specific notifications
        return jsonify({
            'notifications': [],
            'unread_count': 0,
            'module': 'supervisor'
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Error getting supervisor notifications: {e}")
        return jsonify({'error': 'Failed to fetch notifications'}), 500

@bp.route('/supervisor/assign-rooms', methods=['POST'])
def assign_rooms():
    try:
        from flask import session
        user = None
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        assignments = data.get('assignments', [])
        
        if not assignments:
            return jsonify({'error': 'No assignments provided'}), 400
        
        created_assignments = []
        
        for assignment_data in assignments:
            if not all(key in assignment_data for key in ['room_id', 'staff_id']):
                continue
            
            room = Room.query.get(assignment_data['room_id'])
            staff = Staff.query.get(assignment_data['staff_id'])
            
            if not room or not staff:
                continue
            
            # Check if room is already assigned today
            today = date.today()
            existing = RoomAssignment.query.filter(
                RoomAssignment.room_id == room.id,
                db.func.date(RoomAssignment.assigned_at) == today,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).first()
            
            if existing:
                continue
            
            assignment = RoomAssignment(
                room_id=room.id,
                staff_id=staff.id,
                estimated_duration=assignment_data.get('estimated_duration', 30),
                notes=assignment_data.get('notes', '')
            )
            
            db.session.add(assignment)
            created_assignments.append(assignment)
        
        db.session.commit()
        
        # Send notifications to staff
        for assignment in created_assignments:
            NotificationService.notify_room_assigned(assignment)
        
        return jsonify({
            'message': f'{len(created_assignments)} rooms assigned successfully',
            'assignments': [a.to_dict() for a in created_assignments]
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Room assignment error: {str(e)}")
        return jsonify({'error': 'Failed to assign rooms'}), 500

@bp.route('/supervisor/auto-assign1', methods=['POST'])
def auto_assign_rooms1():
    try:
        from flask import session
        user = None
        try:
            from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity
            verify_jwt_in_request(optional=True)
            user_id = get_jwt_identity()
            if user_id:
                user = User.query.get(user_id)
        except Exception:
            pass
        if not user:
            user_id = session.get('user_id')
            if user_id:
                user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Get rooms that need cleaning
        rooms_to_clean = Room.query.filter(
            Room.property_id == property_id,
            Room.status.in_([RoomStatus.VACANT_DIRTY, RoomStatus.OCCUPIED_DIRTY])
        ).all()
        
        # Get available staff
        available_staff = Staff.query.join(User).filter(
            User.property_id == property_id,
            User.role == UserRole.HOUSEKEEPING_STAFF,
            Staff.is_available == True
        ).all()
        
        if not available_staff:
            return jsonify({'error': 'No available staff'}), 400
        
        # Auto-assign using round-robin algorithm
        assignments = RoomService.auto_assign_rooms(rooms_to_clean, available_staff)
        
        return jsonify({
            'message': f'{len(assignments)} rooms auto-assigned',
            'assignments': [a.to_dict() for a in assignments]
        }), 201
        
    except Exception as e:
        current_app.logger.error(f"Auto-assign error: {str(e)}")
        return jsonify({'error': 'Failed to auto-assign rooms'}), 500
@bp.route('/supervisor/staff', methods=['GET'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def get_staff_list(user):
    try:
        property_id = user.property_id
        
        staff_list = db.session.query(Staff, User).join(User).filter(
            User.property_id == property_id,
            User.role.in_([UserRole.HOUSEKEEPING_STAFF, UserRole.MAINTENANCE_STAFF]),
            User.is_active == True
        ).all()
        
        staff_data = []
        for staff, user_obj in staff_list:
            # Get today's assignments
            today = date.today()
            assignments_count = RoomAssignment.query.filter(
                RoomAssignment.staff_id == staff.id,
                db.func.date(RoomAssignment.assigned_at) == today
            ).count()
            
            staff_dict = {
                'id': staff.id,
                'name': f"{user_obj.first_name} {user_obj.last_name}",  # Add this line
                'user': user_obj.to_dict(),
                'employee_id': staff.employee_id,
                'department': staff.department,
                'shift_start': staff.shift_start.strftime('%H:%M') if staff.shift_start else '',
                'shift_end': staff.shift_end.strftime('%H:%M') if staff.shift_end else '',
                'hourly_rate': staff.hourly_rate,
                'skills': staff.skills or [],
                'is_available': staff.is_available,
                'today_assignments': assignments_count,
                'role': user_obj.role.value if hasattr(user_obj.role, 'value') else str(user_obj.role)  # Add this line
            }
            
            staff_data.append(staff_dict)
        
        return jsonify({'staff': staff_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Staff list error: {str(e)}")
        return jsonify({'error': 'Failed to fetch staff list'}), 500

@bp.route('/supervisor/staff', methods=['POST'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def create_staff(user):
    try:
        data = request.get_json()
        
        # Convert time strings to time objects
        shift_start = datetime.strptime(data['shift_start'], '%H:%M').time()
        shift_end = datetime.strptime(data['shift_end'], '%H:%M').time()
        
        # Create user first
        new_user = User(
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            phone=data.get('phone'),
            property_id=user.property_id,
            role=UserRole.HOUSEKEEPING_STAFF if data['department'] == 'housekeeping' else UserRole.MAINTENANCE_STAFF,
            is_active=True
        )
        new_user.set_password('temp123')
        
        db.session.add(new_user)
        db.session.flush()
        
        # Create staff profile
        staff = Staff(
            user_id=new_user.id,
            employee_id=data['employee_id'],
            department=data['department'],
            shift_start=shift_start,  # Use converted time object
            shift_end=shift_end,      # Use converted time object
            hourly_rate=data.get('hourly_rate'),
            skills=data.get('skills', []),
            is_available=True
        )
        
        db.session.add(staff)
        db.session.commit()
        
        return jsonify({'message': 'Staff created successfully'}), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


@bp.route('/supervisor/analytics', methods=['GET'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def get_analytics(user):
    try:
        property_id = user.property_id
        days = request.args.get('days', 7, type=int)
        
        # Import here to avoid circular imports
        from app.services.analytics_service import AnalyticsService
        
        analytics_data = AnalyticsService.get_property_analytics(property_id, days)
        
        return jsonify(analytics_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Analytics error: {str(e)}")
        # Return empty data structure instead of error for better UX
        return jsonify({
            'period': {
                'start_date': (date.today() - timedelta(days=days)).isoformat(),
                'end_date': date.today().isoformat(),
                'days': days
            },
            'housekeeping_performance': {
                'daily_cleaning': [],
                'staff_productivity': []
            },
            'guest_satisfaction': {
                'service_ratings': [],
                'response_times': []
            },
            'maintenance_metrics': {
                'priority_stats': []
            },
            'operational_efficiency': {
                'total_rooms': 0,
                'avg_turnover_minutes': 0,
                'daily_request_volume': 0,
                'efficiency_score': 0
            }
        }), 200


@bp.route('/supervisor/rooms/unassigned', methods=['GET'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def get_unassigned_rooms(user):
    """Get unassigned rooms for supervisor"""
    try:
        property_id = user.property_id
        
        # Get rooms that need cleaning/maintenance and aren't assigned today
        today = date.today()
        
        # Get rooms that are dirty and not assigned today
        assigned_room_ids = db.session.query(RoomAssignment.room_id).filter(
            db.func.date(RoomAssignment.assigned_at) == today,
            RoomAssignment.status.in_(['assigned', 'in_progress'])
        ).subquery()
        
        unassigned_rooms = Room.query.filter(
            Room.property_id == property_id,
            Room.status.in_([RoomStatus.VACANT_DIRTY, RoomStatus.OCCUPIED_DIRTY]),
            ~Room.id.in_(assigned_room_ids)
        ).all()
        
        rooms_data = []
        for room in unassigned_rooms:
            rooms_data.append({
                'id': room.id,
                'number': room.number,
                'floor': room.floor,
                'room_type': room.room_type.value if hasattr(room.room_type, 'value') else str(room.room_type),  # Convert enum to string
                'status': room.status.value if hasattr(room.status, 'value') else str(room.status),  # Convert enum to string
                'priority': 'normal',
                'estimated_duration': 30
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
    """Get staff members for supervisor assignment"""
    try:
        # Get housekeeping staff
        staff_users = User.query.filter(
            User.role.in_(['housekeeping_staff', 'maintenance_staff'])
        ).filter_by(is_active=True).all()
        
        staff_data = []
        for user in staff_users:
            name = (user.first_name or '') + ' ' + (user.last_name or '')
            staff_data.append({
                'id': user.id,
                'name': name.strip(),
                'role': user.role.value if hasattr(user.role, 'value') else str(user.role),
                'email': user.email,
                'is_available': True,  # You can add availability logic
                'phone': user.phone or '',
                'current_assignments': 0  # You can calculate this
            })
        
        return jsonify({
            'staff': staff_data,
            'total': len(staff_data)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting staff: {e}")
        return jsonify({'error': 'Failed to fetch staff'}), 500


# Test endpoint to create sample data
@bp.route('/supervisor/create-sample-data', methods=['POST'])
def create_sample_data():
    """Create sample data for testing"""
    try:
        from app.models.user import UserRole
        
        # Create sample rooms if they don't exist
        if Room.query.count() == 0:
            sample_rooms = [
                Room(number='101', floor=1, room_type='Standard', status='dirty'),
                Room(number='102', floor=1, room_type='Standard', status='dirty'),
                Room(number='201', floor=2, room_type='Deluxe', status='dirty'),
                Room(number='202', floor=2, room_type='Deluxe', status='clean'),
                Room(number='301', floor=3, room_type='Suite', status='dirty'),
            ]
            for room in sample_rooms:
                db.session.add(room)
        
        # Create sample staff if they don't exist
        existing_staff = User.query.filter_by(role=UserRole.HOUSEKEEPING_STAFF).count()
        if existing_staff < 3:
            sample_staff = [
                User(
                    email='alice@hotel.com',
                    first_name='Alice',
                    last_name='Johnson',
                    role=UserRole.HOUSEKEEPING_STAFF,
                    is_active=True
                ),
                User(
                    email='bob@hotel.com',
                    first_name='Bob',
                    last_name='Smith',
                    role=UserRole.HOUSEKEEPING_STAFF,
                    is_active=True
                ),
                User(
                    email='carol@hotel.com',
                    first_name='Carol',
                    last_name='Williams',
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

#


@bp.route('/supervisor/staff', methods=['GET'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def get_supervisor_staff_for_assignments(user):
    """Get staff members for supervisor assignment"""
    try:
        property_id = user.property_id
        
        # Get staff with their availability
        staff_list = db.session.query(Staff, User).join(User).filter(
            User.property_id == property_id,
            User.role.in_([UserRole.HOUSEKEEPING_STAFF, UserRole.MAINTENANCE_STAFF]),
            User.is_active == True
        ).all()
        
        staff_data = []
        for staff, staff_user in staff_list:
            # Get current assignments count
            today = date.today()
            assignments_count = RoomAssignment.query.filter(
                RoomAssignment.staff_id == staff.id,
                db.func.date(RoomAssignment.assigned_at) == today,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).count()
            
            name = f"{staff_user.first_name} {staff_user.last_name}"
            staff_data.append({
                'id': staff.id,
                'name': name.strip(),
                'role': staff_user.role.value if hasattr(staff_user.role, 'value') else str(staff_user.role),
                'email': staff_user.email,
                'is_available': staff.is_available,
                'phone': staff_user.phone or '',
                'current_assignments': assignments_count
            })
        
        return jsonify({
            'staff': staff_data,
            'total': len(staff_data)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting staff: {e}")
        return jsonify({'error': 'Failed to fetch staff'}), 500

@bp.route('/supervisor/assignments/today', methods=['GET'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def get_todays_assignments(user):
    """Get today's room assignments"""
    try:
        property_id = user.property_id
        today = datetime.utcnow().date()
        
        # Get assignments for today with staff and room info
        assignments = db.session.query(RoomAssignment, Room, Staff, User).join(
            Room, RoomAssignment.room_id == Room.id
        ).join(
            Staff, RoomAssignment.staff_id == Staff.id
        ).join(
            User, Staff.user_id == User.id
        ).filter(
            User.property_id == property_id,
            db.func.date(RoomAssignment.assigned_at) == today
        ).all()

        assignments_data = []
        for assignment, room, staff, staff_user in assignments:
            assignments_data.append({
                'id': assignment.id,
                'staff_id': assignment.staff_id,
                'staff_name': f"{staff_user.first_name} {staff_user.last_name}",
                'room_id': assignment.room_id,
                'room_number': room.number,
                'status': assignment.status,
                'assigned_at': assignment.assigned_at.isoformat() if assignment.assigned_at else None,
                'estimated_duration': assignment.estimated_duration or 30,
                'notes': assignment.notes or '',
                'priority': getattr(assignment, 'priority', 'normal')
            })

        return jsonify({
            'assignments': assignments_data,
            'total': len(assignments_data)
        })
        
    except Exception as e:
        current_app.logger.error(f"Error getting assignments: {e}")
        return jsonify({'error': 'Failed to fetch assignments'}), 500

@bp.route('/supervisor/assign-rooms', methods=['POST'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def assign_rooms_to_staff(user):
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
            estimated_duration = assignment_data.get('estimated_duration', 30)
            
            if not room_id or not staff_id:
                continue
            
            # Verify room and staff exist and belong to the property
            room = Room.query.filter_by(id=room_id, property_id=user.property_id).first()
            staff = Staff.query.join(User).filter(
                Staff.id == staff_id,
                User.property_id == user.property_id
            ).first()
            
            if not room or not staff:
                continue
            
            # Check if room is already assigned today
            today = date.today()
            existing = RoomAssignment.query.filter(
                RoomAssignment.room_id == room.id,
                db.func.date(RoomAssignment.assigned_at) == today,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).first()
            
            if existing:
                continue
            
            # Create room assignment
            assignment = RoomAssignment(
                room_id=room.id,
                staff_id=staff.id,
                estimated_duration=estimated_duration,
                notes=notes,
                status='assigned',
                assigned_at=datetime.utcnow()
            )
            
            db.session.add(assignment)
            created_assignments.append({
                'room_id': room_id,
                'staff_id': staff_id,
                'assignment_id': assignment.id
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
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def auto_assign_rooms(user):
    """Automatically assign rooms to available staff"""
    try:
        property_id = user.property_id
        today = date.today()
        
        # Get unassigned rooms
        assigned_room_ids = db.session.query(RoomAssignment.room_id).filter(
            db.func.date(RoomAssignment.assigned_at) == today,
            RoomAssignment.status.in_(['assigned', 'in_progress'])
        ).subquery()
        
        unassigned_rooms = Room.query.filter(
            Room.property_id == property_id,
            Room.status.in_([RoomStatus.VACANT_DIRTY, RoomStatus.OCCUPIED_DIRTY]),
            ~Room.id.in_(assigned_room_ids)
        ).all()
        
        # Get available staff
        available_staff = Staff.query.join(User).filter(
            User.property_id == property_id,
            User.role == UserRole.HOUSEKEEPING_STAFF,
            User.is_active == True,
            Staff.is_available == True
        ).all()
        
        if not available_staff:
            return jsonify({'error': 'No available staff for assignment'}), 400
        
        if not unassigned_rooms:
            return jsonify({'message': 'No rooms to assign', 'assigned_count': 0}), 200
        
        assignments_created = 0
        staff_index = 0
        
        for room in unassigned_rooms:
            # Round-robin assignment
            staff_member = available_staff[staff_index % len(available_staff)]
            
            # Create room assignment
            assignment = RoomAssignment(
                room_id=room.id,
                staff_id=staff_member.id,
                estimated_duration=30,
                notes="Auto-assigned room cleaning",
                status='assigned',
                assigned_at=datetime.utcnow()
            )
            
            db.session.add(assignment)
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

# Create sample rooms for testing if needed
@bp.route('/supervisor/create-sample-rooms', methods=['POST'])
@require_session_auth(roles=[UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER])
def create_sample_rooms(user):
    """Create sample rooms for testing"""
    try:
        property_id = user.property_id
        
        # Check if rooms already exist for this property
        existing_rooms = Room.query.filter_by(property_id=property_id).count()
        if existing_rooms > 0:
            return jsonify({'message': f'Property already has {existing_rooms} rooms'}), 200
        
        # Create sample rooms
        sample_rooms = [
            Room(number='101', floor=1, room_type='Standard', status=RoomStatus.VACANT_DIRTY, property_id=property_id),
            Room(number='102', floor=1, room_type='Standard', status=RoomStatus.VACANT_DIRTY, property_id=property_id),
            Room(number='103', floor=1, room_type='Deluxe', status=RoomStatus.OCCUPIED_DIRTY, property_id=property_id),
            Room(number='201', floor=2, room_type='Standard', status=RoomStatus.VACANT_DIRTY, property_id=property_id),
            Room(number='202', floor=2, room_type='Deluxe', status=RoomStatus.VACANT_DIRTY, property_id=property_id),
            Room(number='203', floor=2, room_type='Suite', status=RoomStatus.OCCUPIED_DIRTY, property_id=property_id),
            Room(number='301', floor=3, room_type='Suite', status=RoomStatus.VACANT_CLEAN, property_id=property_id),
            Room(number='302', floor=3, room_type='Suite', status=RoomStatus.VACANT_DIRTY, property_id=property_id),
        ]
        
        for room in sample_rooms:
            db.session.add(room)
        
        db.session.commit()
        
        return jsonify({
            'message': f'Created {len(sample_rooms)} sample rooms',
            'rooms_created': len(sample_rooms)
        })
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Error creating sample rooms: {e}")
        return jsonify({'error': 'Failed to create sample rooms'}), 500
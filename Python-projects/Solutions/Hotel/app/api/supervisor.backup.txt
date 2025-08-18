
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

@bp.route('/supervisor/dashboard', methods=['GET'])
@bp.route('/notifications', methods=['GET'])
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
def get_staff_list():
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
        
        staff_list = db.session.query(Staff, User).join(User).filter(
            User.property_id == property_id,
            User.role.in_([UserRole.HOUSEKEEPING_STAFF, UserRole.MAINTENANCE_STAFF])
        ).all()
        
        staff_data = []
        for staff, user_obj in staff_list:
            staff_dict = staff.to_dict()
            staff_dict['user'] = user_obj.to_dict()
            
            # Get today's assignments
            today = date.today()
            assignments_count = RoomAssignment.query.filter(
                RoomAssignment.staff_id == staff.id,
                db.func.date(RoomAssignment.assigned_at) == today
            ).count()
            
            staff_dict['today_assignments'] = assignments_count
            staff_data.append(staff_dict)
        
        return jsonify({'staff': staff_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Staff list error: {str(e)}")
        return jsonify({'error': 'Failed to fetch staff list'}), 500

@bp.route('/supervisor/analytics', methods=['GET'])
def get_analytics():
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
        days = request.args.get('days', 7, type=int)
        
        analytics_data = AnalyticsService.get_property_analytics(property_id, days)
        
        return jsonify(analytics_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Analytics error: {str(e)}")
        return jsonify({'error': 'Failed to fetch analytics'}), 500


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

@bp.route('/supervisor/assignments/today', methods=['GET'])
def get_todays_assignments():
    """Get today's room assignments"""
    try:
        today = datetime.utcnow().date()
        from app.models.room import RoomAssignment, Room
        from app.models.user import Staff, User
        assignments = RoomAssignment.query.filter(
            db.func.date(RoomAssignment.assigned_at) == today
        ).all()

        assignments_data = []
        for assignment in assignments:
            staff_profile = Staff.query.get(assignment.staff_id)
            staff_user = User.query.get(staff_profile.user_id) if staff_profile else None
            room = Room.query.get(assignment.room_id)

            assignments_data.append({
                'id': assignment.id,
                'staff_id': assignment.staff_id,
                'staff_name': f"{staff_user.first_name} {staff_user.last_name}" if staff_user else 'Unassigned',
                'room_id': assignment.room_id,
                'room_number': room.number if room else 'Unknown',
                'status': assignment.status,
                'assigned_at': assignment.assigned_at.isoformat() if assignment.assigned_at else None,
                'estimated_duration': assignment.estimated_duration or 30,
                'notes': assignment.notes or ''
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
            
            # Create work order for the assignment
            work_order = WorkOrder(
                title=f"Clean Room {Room.query.get(room_id).number if Room.query.get(room_id) else room_id}",
                description=notes or "Room cleaning assignment",
                room_id=room_id,
                assigned_to=staff_id,
                status='pending',
                priority=priority,
                type='cleaning',
                created_by=1,  # You can get this from session/JWT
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
            User.role.in_(['housekeeping_staff'])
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
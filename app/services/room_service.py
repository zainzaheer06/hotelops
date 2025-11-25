from app import db
from app.models.room import Room, RoomAssignment, RoomStatus
from app.models.user import Staff, User, UserRole
from datetime import datetime, date

class RoomService:
    @staticmethod
    def auto_assign_rooms(rooms, staff_list):
        if not rooms or not staff_list:
            return []
        assignments = []
        staff_index = 0
        for room in rooms:
            today = date.today()
            existing = RoomAssignment.query.filter(
                RoomAssignment.room_id == room.id,
                db.func.date(RoomAssignment.assigned_at) == today,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).first()
            if existing:
                continue
            staff = staff_list[staff_index % len(staff_list)]
            duration_map = {
                'standard': 30,
                'deluxe': 45,
                'suite': 60,
                'presidential': 90
            }
            base_duration = duration_map.get(room.room_type.value, 30)
            if room.status == RoomStatus.OCCUPIED_DIRTY:
                base_duration += 15
            assignment = RoomAssignment(
                room_id=room.id,
                staff_id=staff.id,
                estimated_duration=base_duration,
                notes=f"Auto-assigned on {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            )
            db.session.add(assignment)
            assignments.append(assignment)
            staff_index += 1
        db.session.commit()
        return assignments
    @staticmethod
    def get_room_cleaning_priority(room):
        priority_score = 0
        status_priority = {
            RoomStatus.VACANT_DIRTY: 10,
            RoomStatus.OCCUPIED_DIRTY: 8,
            RoomStatus.MAINTENANCE_REQUIRED: 6
        }
        priority_score += status_priority.get(room.status, 0)
        if hasattr(room, 'upcoming_checkin'):
            priority_score += 20
        if room.room_type.value in ['suite', 'presidential']:
            priority_score += 5
        return priority_score
    @staticmethod
    def optimize_staff_schedule(property_id, date_obj):
        rooms = Room.query.filter_by(property_id=property_id).filter(
            Room.status.in_([RoomStatus.VACANT_DIRTY, RoomStatus.OCCUPIED_DIRTY])
        ).all()
        available_staff = Staff.query.join(User).filter(
            User.property_id == property_id,
            User.role == UserRole.HOUSEKEEPING_STAFF,
            Staff.is_available == True
        ).all()
        rooms.sort(key=lambda r: RoomService.get_room_cleaning_priority(r), reverse=True)
        return RoomService.auto_assign_rooms(rooms, available_staff)

# create_test_data.py - Run this script to create test data

from app import create_app, db
from app.models import User, Room, WorkOrder
from app.models.user import UserRole

app = create_app()

with app.app_context():
    # Create test property
    from app.models import Property
    property = Property.query.first()
    if not property:
        property = Property(name='HotelOps Test Property', address='123 Main St', city='Testville', country='Testland')
        db.session.add(property)
        db.session.commit()
        print("✅ Created test property")

    # Create supervisor user
    supervisor = User.query.filter_by(role=UserRole.HOUSEKEEPING_SUPERVISOR).first()
    if not supervisor:
        supervisor = User(
            email='supervisor@hotel.com',
            first_name='Super',
            last_name='Visor',
            role=UserRole.HOUSEKEEPING_SUPERVISOR,
            property_id=property.id,
            is_active=True
        )
        supervisor.set_password('password123')
        db.session.add(supervisor)
        db.session.commit()
        print("✅ Created supervisor user")

    # Create test rooms
    if Room.query.count() == 0:
        from app.models.room import RoomType, RoomStatus
        rooms = [
            Room(number='101', floor=1, room_type=RoomType.STANDARD, status=RoomStatus.VACANT_DIRTY, property_id=property.id),
            Room(number='102', floor=1, room_type=RoomType.STANDARD, status=RoomStatus.VACANT_DIRTY, property_id=property.id),
            Room(number='103', floor=1, room_type=RoomType.STANDARD, status=RoomStatus.VACANT_CLEAN, property_id=property.id),
            Room(number='201', floor=2, room_type=RoomType.DELUXE, status=RoomStatus.VACANT_DIRTY, property_id=property.id),
            Room(number='202', floor=2, room_type=RoomType.DELUXE, status=RoomStatus.VACANT_DIRTY, property_id=property.id),
            Room(number='301', floor=3, room_type=RoomType.SUITE, status=RoomStatus.VACANT_DIRTY, property_id=property.id),
        ]
        for room in rooms:
            db.session.add(room)
        db.session.commit()
        print("✅ Created test rooms")

    # Create test staff
    from app.models.user import Staff
    staff_users = User.query.filter(User.role==UserRole.HOUSEKEEPING_STAFF, User.property_id==property.id).all()
    if len(staff_users) < 3:
        staff = [
            User(email='alice@hotel.com', first_name='Alice', last_name='Johnson', role=UserRole.HOUSEKEEPING_STAFF, property_id=property.id, is_active=True),
            User(email='bob@hotel.com', first_name='Bob', last_name='Smith', role=UserRole.HOUSEKEEPING_STAFF, property_id=property.id, is_active=True),
            User(email='carol@hotel.com', first_name='Carol', last_name='Williams', role=UserRole.HOUSEKEEPING_STAFF, property_id=property.id, is_active=True),
        ]
        for member in staff:
            member.set_password('password123')
            db.session.add(member)
        db.session.commit()
        print("✅ Created test staff users")
        staff_users = User.query.filter(User.role==UserRole.HOUSEKEEPING_STAFF, User.property_id==property.id).all()

    # Create staff profiles
    for user in staff_users:
        staff_profile = Staff.query.filter_by(user_id=user.id).first()
        if not staff_profile:
            staff_profile = Staff(user_id=user.id, employee_id=f"EMP{user.id:03d}", department="Housekeeping", shift_start=None, shift_end=None, skills=[], hourly_rate=15.0, is_available=True)
            db.session.add(staff_profile)
    db.session.commit()

    # Create room assignments for today
    from app.models.room import RoomAssignment
    from datetime import datetime
    rooms = Room.query.filter_by(property_id=property.id).all()
    staff_profiles = Staff.query.all()
    if rooms and staff_profiles:
        for i, room in enumerate(rooms):
            staff = staff_profiles[i % len(staff_profiles)]
            assignment = RoomAssignment.query.filter_by(room_id=room.id, staff_id=staff.id).first()
            if not assignment:
                assignment = RoomAssignment(room_id=room.id, staff_id=staff.id, assigned_at=datetime.utcnow(), status='assigned')
                db.session.add(assignment)
        db.session.commit()
        print("✅ Created room assignments")

    print("✅ Test data created successfully!")
    print("Now refresh your room assignments page.")
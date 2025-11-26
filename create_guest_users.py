"""
Script to create guest user accounts with room assignments
"""
from app import create_app, db
from app.models.user import User, UserRole, Guest
from app.models.room import Room
from datetime import datetime, timedelta

app = create_app()

with app.app_context():
    print("\n" + "="*60)
    print("CREATING GUEST USERS")
    print("="*60 + "\n")
    
    # Get available rooms
    rooms = Room.query.filter_by(property_id=1).limit(5).all()
    
    if not rooms:
        print("❌ No rooms found! Please create rooms first.")
        exit(1)
    
    # Guest data
    guests_data = [
        {
            'email': 'guest1@example.com',
            'password': 'guest123',
            'first_name': 'John',
            'last_name': 'Smith',
            'phone': '+1234567001'
        },
        {
            'email': 'guest2@example.com',
            'password': 'guest123',
            'first_name': 'Jane',
            'last_name': 'Doe',
            'phone': '+1234567002'
        },
        {
            'email': 'guest3@example.com',
            'password': 'guest123',
            'first_name': 'Bob',
            'last_name': 'Wilson',
            'phone': '+1234567003'
        },
    ]
    
    created_count = 0
    
    for i, guest_data in enumerate(guests_data):
        # Check if user already exists
        existing_user = User.query.filter_by(email=guest_data['email']).first()
        
        if existing_user:
            print(f"⚠️  User {guest_data['email']} already exists, skipping...")
            continue
        
        # Create user
        user = User(
            email=guest_data['email'],
            first_name=guest_data['first_name'],
            last_name=guest_data['last_name'],
            phone=guest_data['phone'],
            role=UserRole.GUEST,
            property_id=1,
            is_active=True
        )
        user.set_password(guest_data['password'])
        db.session.add(user)
        db.session.flush()
        
        # Assign room
        room = rooms[i % len(rooms)]
        
        # Create guest profile
        booking_ref = f"BK{datetime.now().strftime('%Y%m%d')}{user.id:04d}"
        guest = Guest(
            user_id=user.id,
            room_id=room.id,
            booking_reference=booking_ref,
            check_in_date=datetime.now(),
            check_out_date=datetime.now() + timedelta(days=3),
            number_of_guests=2,
            special_requests='',
            preferences={}
        )
        db.session.add(guest)
        
        print(f"✅ Created: {guest_data['email']}")
        print(f"   Name: {guest_data['first_name']} {guest_data['last_name']}")
        print(f"   Room: {room.number}")
        print(f"   Booking: {booking_ref}")
        print()
        
        created_count += 1
    
    db.session.commit()
    
    print("="*60)
    print(f"✅ Created {created_count} guest user(s)")
    print("="*60)
    print("\nGuest Login Credentials:")
    print("Email: guest1@example.com | Password: guest123")
    print("Email: guest2@example.com | Password: guest123")
    print("Email: guest3@example.com | Password: guest123")
    print()

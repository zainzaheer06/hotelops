#!/usr/bin/env python3
"""
Script to create guest users for the Hotel Management System
This script creates realistic guest users with booking references
"""

import os
import sys
import random
from datetime import datetime, timedelta, date

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User, UserRole, Guest
from app.models.room import Room
from app.models.hotel import Property

def create_guest_users():
    """Create guest users with realistic data"""
    
    # Sample guest data
    guest_data = [
        {
            'first_name': 'John',
            'last_name': 'Smith',
            'email': 'john.smith@gmail.com',
            'phone': '+1-555-0101',
            'password': 'guest123',
            'preferences': {'room_type': 'suite', 'floor_preference': 'high', 'dietary': 'vegetarian'},
            'special_requests': 'Late check-in expected, prefer quiet room'
        },
        {
            'first_name': 'Sarah',
            'last_name': 'Johnson',
            'email': 'sarah.j@yahoo.com',
            'phone': '+1-555-0102',
            'password': 'guest123',
            'preferences': {'room_type': 'deluxe', 'smoking': False, 'accessibility': True},
            'special_requests': 'Wheelchair accessible room required'
        },
        {
            'first_name': 'Michael',
            'last_name': 'Brown',
            'email': 'mike.brown@outlook.com',
            'phone': '+1-555-0103',
            'password': 'guest123',
            'preferences': {'room_type': 'standard', 'floor_preference': 'low'},
            'special_requests': 'Business traveler, need early breakfast'
        },
        {
            'first_name': 'Emily',
            'last_name': 'Davis',
            'email': 'emily.davis@email.com',
            'phone': '+1-555-0104',
            'password': 'guest123',
            'preferences': {'room_type': 'suite', 'view': 'ocean', 'amenities': ['spa', 'gym']},
            'special_requests': 'Celebrating anniversary, champagne and flowers requested'
        },
        {
            'first_name': 'David',
            'last_name': 'Wilson',
            'email': 'david.wilson@gmail.com',
            'phone': '+1-555-0105',
            'password': 'guest123',
            'preferences': {'room_type': 'deluxe', 'temperature': 'cool'},
            'special_requests': 'Extended stay guest, weekly housekeeping'
        },
        {
            'first_name': 'Jessica',
            'last_name': 'Martinez',
            'email': 'jess.martinez@email.com',
            'phone': '+1-555-0106',
            'password': 'guest123',
            'preferences': {'room_type': 'standard', 'children': 2},
            'special_requests': 'Family with children, need extra beds and child-safe room'
        },
        {
            'first_name': 'Robert',
            'last_name': 'Anderson',
            'email': 'robert.anderson@business.com',
            'phone': '+1-555-0107',
            'password': 'guest123',
            'preferences': {'room_type': 'suite', 'work_space': True, 'wifi': 'premium'},
            'special_requests': 'Business meetings in room, need conference setup'
        },
        {
            'first_name': 'Lisa',
            'last_name': 'Thompson',
            'email': 'lisa.thompson@email.com',
            'phone': '+1-555-0108',
            'password': 'guest123',
            'preferences': {'room_type': 'deluxe', 'pets': True},
            'special_requests': 'Traveling with small dog, pet-friendly room needed'
        },
        {
            'first_name': 'Mark',
            'last_name': 'Garcia',
            'email': 'mark.garcia@tech.com',
            'phone': '+1-555-0109',
            'password': 'guest123',
            'preferences': {'room_type': 'standard', 'tech_amenities': True},
            'special_requests': 'Tech conference attendee, multiple device charging needed'
        },
        {
            'first_name': 'Amanda',
            'last_name': 'Lee',
            'email': 'amanda.lee@fashion.com',
            'phone': '+1-555-0110',
            'password': 'guest123',
            'preferences': {'room_type': 'suite', 'style': 'modern', 'spa_access': True},
            'special_requests': 'Fashion week attendee, need garment steamer and full-length mirror'
        },
        {
            'first_name': 'Christopher',
            'last_name': 'Taylor',
            'email': 'chris.taylor@sports.com',
            'phone': '+1-555-0111',
            'password': 'guest123',
            'preferences': {'room_type': 'standard', 'gym_access': True, 'early_riser': True},
            'special_requests': 'Athlete, need gym access and protein meal options'
        },
        {
            'first_name': 'Michelle',
            'last_name': 'White',
            'email': 'michelle.white@art.com',
            'phone': '+1-555-0112',
            'password': 'guest123',
            'preferences': {'room_type': 'deluxe', 'natural_light': True, 'quiet': True},
            'special_requests': 'Artist retreat, need quiet space and good lighting for work'
        }
    ]
    
    # Get available rooms
    available_rooms = Room.query.filter(
        Room.status.in_(['vacant_clean', 'vacant_dirty'])
    ).all()
    
    if not available_rooms:
        print("⚠️  No available rooms found. Creating some rooms first...")
        # Create some basic rooms
        property_obj = Property.query.first()
        if not property_obj:
            property_obj = Property(
                name="Grand Hotel",
                address="123 Main Street",
                city="Downtown",
                state="NY",
                country="USA",
                phone="+1-555-0001"
            )
            db.session.add(property_obj)
            db.session.commit()
        
        from app.models.room import RoomStatus, RoomType
        for i in range(1, 21):  # Create 20 rooms
            room = Room(
                property_id=property_obj.id,
                number=f"10{i:02d}",
                floor=(i-1)//10 + 1,
                room_type=random.choice([RoomType.STANDARD, RoomType.DELUXE, RoomType.SUITE]),
                status=RoomStatus.VACANT_CLEAN,
                max_occupancy=2
            )
            db.session.add(room)
        
        db.session.commit()
        available_rooms = Room.query.filter(
            Room.status.in_(['vacant_clean', 'vacant_dirty'])
        ).all()
    
    created_guests = []
    
    print("🏨 Creating Guest Users")
    print("=" * 50)
    
    for guest_info in guest_data:
        try:
            # Check if user already exists
            existing_user = User.query.filter_by(email=guest_info['email']).first()
            if existing_user:
                print(f"⚠️  User {guest_info['email']} already exists, skipping...")
                continue
            
            # Create User
            user = User(
                email=guest_info['email'],
                phone=guest_info['phone'],
                first_name=guest_info['first_name'],
                last_name=guest_info['last_name'],
                role=UserRole.GUEST,
                is_active=True
            )
            user.set_password(guest_info['password'])
            db.session.add(user)
            db.session.flush()  # Get user ID without committing
            
            # Generate booking reference
            booking_ref = f"BK{datetime.now().year}{user.id:04d}{random.randint(10, 99)}"
            
            # Create realistic check-in and check-out dates
            # Some guests checking in today, some future bookings, some past stays
            date_offset = random.randint(-7, 30)  # -7 days to +30 days
            check_in_date = datetime.now() + timedelta(days=date_offset)
            stay_duration = random.randint(1, 7)  # 1 to 7 nights
            check_out_date = check_in_date + timedelta(days=stay_duration)
            
            # Assign room for current/future guests
            room_id = None
            if date_offset >= -1:  # Current or future guests get rooms
                if available_rooms:
                    room = random.choice(available_rooms)
                    room_id = room.id
                    # Remove room from available list for current guests
                    if date_offset <= 1:
                        available_rooms.remove(room)
            
            # Create Guest profile
            guest = Guest(
                user_id=user.id,
                booking_reference=booking_ref,
                check_in_date=check_in_date,
                check_out_date=check_out_date,
                room_id=room_id,
                preferences=guest_info['preferences'],
                special_requests=guest_info['special_requests']
            )
            db.session.add(guest)
            
            created_guests.append({
                'name': f"{guest_info['first_name']} {guest_info['last_name']}",
                'email': guest_info['email'],
                'booking_ref': booking_ref,
                'room': f"Room {room.number}" if room_id else "No room assigned",
                'check_in': check_in_date.strftime('%Y-%m-%d'),
                'check_out': check_out_date.strftime('%Y-%m-%d'),
                'status': 'Current Guest' if -1 <= date_offset <= 1 else 'Future Booking' if date_offset > 1 else 'Past Guest'
            })
            
            print(f"✅ Created guest: {guest_info['first_name']} {guest_info['last_name']} ({booking_ref})")
            
        except Exception as e:
            print(f"❌ Error creating guest {guest_info['email']}: {e}")
            db.session.rollback()
            continue
    
    # Commit all changes
    try:
        db.session.commit()
        print(f"\n🎉 Successfully created {len(created_guests)} guest users!")
        
        # Print summary
        print("\n📊 Guest Summary:")
        print("-" * 80)
        print(f"{'Name':<20} {'Email':<25} {'Booking Ref':<12} {'Room':<10} {'Check-in':<12} {'Status':<15}")
        print("-" * 80)
        
        for guest in created_guests:
            print(f"{guest['name']:<20} {guest['email']:<25} {guest['booking_ref']:<12} {guest['room']:<10} {guest['check_in']:<12} {guest['status']:<15}")
        
        # Print login credentials
        print(f"\n🔑 Guest Login Credentials:")
        print("-" * 40)
        print("All guests can login with:")
        print("Password: guest123")
        print("\nExample logins:")
        for guest in created_guests[:3]:
            print(f"Email: {guest['email']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error committing to database: {e}")
        db.session.rollback()
        return False

def create_additional_guests(count=5):
    """Create additional random guests"""
    
    first_names = ['Alex', 'Jordan', 'Taylor', 'Morgan', 'Casey', 'Riley', 'Avery', 'Quinn', 'Sage', 'River']
    last_names = ['Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis', 'Rodriguez', 'Martinez']
    
    print(f"\n🔄 Creating {count} additional guest users...")
    
    for i in range(count):
        try:
            first_name = random.choice(first_names)
            last_name = random.choice(last_names)
            email = f"{first_name.lower()}.{last_name.lower()}{random.randint(100, 999)}@email.com"
            
            # Check if email exists
            if User.query.filter_by(email=email).first():
                continue
            
            user = User(
                email=email,
                phone=f"+1-555-{random.randint(1000, 9999)}",
                first_name=first_name,
                last_name=last_name,
                role=UserRole.GUEST,
                is_active=True
            )
            user.set_password('guest123')
            db.session.add(user)
            db.session.flush()
            
            # Create guest profile
            booking_ref = f"BK{datetime.now().year}{user.id:04d}{random.randint(10, 99)}"
            check_in_date = datetime.now() + timedelta(days=random.randint(1, 60))
            check_out_date = check_in_date + timedelta(days=random.randint(1, 5))
            
            guest = Guest(
                user_id=user.id,
                booking_reference=booking_ref,
                check_in_date=check_in_date,
                check_out_date=check_out_date,
                preferences={'room_type': random.choice(['standard', 'deluxe', 'suite'])},
                special_requests=f"Generated guest #{i+1}"
            )
            db.session.add(guest)
            
            print(f"✅ Created: {first_name} {last_name} ({email})")
            
        except Exception as e:
            print(f"❌ Error: {e}")
            continue
    
    db.session.commit()
    print(f"🎉 Created {count} additional guests!")

def main():
    """Main function"""
    print("🏨 Hotel Guest User Creation Script")
    print("=" * 50)
    
    # Create Flask app context
    app = create_app()
    
    with app.app_context():
        try:
            # Create main guest users
            success = create_guest_users()
            
            if success:
                # Ask if user wants to create additional guests
                while True:
                    choice = input("\nDo you want to create additional random guests? (y/N): ").lower()
                    if choice in ['y', 'yes']:
                        try:
                            count = int(input("How many additional guests? (default 5): ") or "5")
                            create_additional_guests(count)
                            break
                        except ValueError:
                            print("Please enter a valid number.")
                    else:
                        break
                
                print("\n" + "=" * 50)
                print("✅ Guest user creation completed!")
                print("\n📱 For mobile app testing:")
                print("   - Use any guest email from above")
                print("   - Password: guest123")
                print("   - Guest users can create service requests")
                
                print("\n💻 For web interface:")
                print("   - Front office staff can see all guest bookings")
                print("   - Guests appear in check-in/check-out systems")
                
        except Exception as e:
            print(f"❌ Script error: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()

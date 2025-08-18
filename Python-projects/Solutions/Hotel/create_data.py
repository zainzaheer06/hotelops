#!/usr/bin/env python3
"""
Simple demo data creation script for HotelOps AI
Creates minimal data needed for login and testing
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User, UserRole, Staff
from app.models.hotel import Hotel, Property
from app.models.room import Room, RoomType, RoomStatus
from datetime import time

def create_simple_demo():
    app = create_app()
    
    with app.app_context():
        try:
            # Drop all tables and recreate
            print("🗑️  Dropping existing tables...")
            db.drop_all()
            
            print("🏗️  Creating new tables...")
            db.create_all()
            
            # 1. Create hotel first
            print("🏨 Creating hotel...")
            hotel = Hotel(
                name="Demo Hotel",
                address="123 Demo Street",
                city="Demo City",
                country="USA",
                timezone="UTC"
            )
            db.session.add(hotel)
            db.session.commit()  # Commit to get ID
            
            # 2. Create property
            print("🏢 Creating property...")
            property = Property(
                hotel_id=hotel.id,
                name="Main Building",
                room_count=20,
                floor_count=3,
                property_type="hotel"
            )
            db.session.add(property)
            db.session.commit()  # Commit to get ID
            
            # 3. Create rooms
            print("🚪 Creating rooms...")
            for floor in range(1, 4):  # 3 floors
                for room_num in range(1, 8):  # 7 rooms per floor
                    room_number = f"{floor}{room_num:02d}"
                    room = Room(
                        property_id=property.id,
                        number=room_number,
                        floor=floor,
                        room_type=RoomType.STANDARD,
                        status=RoomStatus.VACANT_CLEAN,
                        max_occupancy=2
                    )
                    db.session.add(room)
            
            db.session.commit()  # Commit rooms
            
            # 4. Create supervisor user
            print("👨‍💼 Creating supervisor...")
            supervisor = User(
                email="supervisor@hotel.com",
                first_name="John",
                last_name="Supervisor",
                role=UserRole.HOUSEKEEPING_SUPERVISOR,
                property_id=property.id
            )
            supervisor.set_password("password123")
            db.session.add(supervisor)
            db.session.commit()  # Commit to get user ID
            
            # 5. Create supervisor staff profile
            supervisor_staff = Staff(
                user_id=supervisor.id,
                employee_id="SUP001",
                department="housekeeping",
                shift_start=time(8, 0),
                shift_end=time(16, 0),
                is_available=True
            )
            db.session.add(supervisor_staff)
            
            # 6. Create manager
            print("👩‍💼 Creating manager...")
            manager = User(
                email="manager@hotel.com",
                first_name="Emma",
                last_name="Manager",
                role=UserRole.MANAGER,
                property_id=property.id
            )
            manager.set_password("password123")
            db.session.add(manager)
            db.session.commit()  # Commit to get user ID
            
            # 7. Create manager staff profile
            manager_staff = Staff(
                user_id=manager.id,
                employee_id="MGR001",
                department="management",
                shift_start=time(7, 0),
                shift_end=time(19, 0),
                is_available=True
            )
            db.session.add(manager_staff)
            
            # 8. Create housekeeping staff
            print("🧹 Creating housekeeping staff...")
            hk_users = []
            hk_names = [("Alice", "Johnson"), ("Bob", "Smith"), ("Carol", "Davis")]
            
            for i, (first, last) in enumerate(hk_names):
                user = User(
                    email=f"{first.lower()}@hotel.com",
                    first_name=first,
                    last_name=last,
                    role=UserRole.HOUSEKEEPING_STAFF,
                    property_id=property.id
                )
                user.set_password("password123")
                db.session.add(user)
                hk_users.append(user)
            
            db.session.commit()  # Commit to get user IDs
            
            # Create staff profiles for housekeeping
            for i, user in enumerate(hk_users):
                staff = Staff(
                    user_id=user.id,
                    employee_id=f"HK{i+1:03d}",
                    department="housekeeping",
                    shift_start=time(8, 0),
                    shift_end=time(16, 0),
                    is_available=True
                )
                db.session.add(staff)
            
            # 9. Create front office user
            print("🏨 Creating front office...")
            fo_user = User(
                email="frontoffice@hotel.com",
                first_name="Sarah",
                last_name="Reception",
                role=UserRole.FRONT_OFFICE,
                property_id=property.id
            )
            fo_user.set_password("password123")
            db.session.add(fo_user)
            db.session.commit()
            
            fo_staff = Staff(
                user_id=fo_user.id,
                employee_id="FO001",
                department="front_office",
                shift_start=time(7, 0),
                shift_end=time(15, 0),
                is_available=True
            )
            db.session.add(fo_staff)
            
            # 10. Create maintenance user
            print("🔧 Creating maintenance...")
            maint_user = User(
                email="maintenance@hotel.com",
                first_name="Mike",
                last_name="Technician",
                role=UserRole.MAINTENANCE_STAFF,
                property_id=property.id
            )
            maint_user.set_password("password123")
            db.session.add(maint_user)
            db.session.commit()
            
            maint_staff = Staff(
                user_id=maint_user.id,
                employee_id="MT001",
                department="maintenance",
                shift_start=time(8, 0),
                shift_end=time(16, 0),
                is_available=True
            )
            db.session.add(maint_staff)
            
            # Final commit
            db.session.commit()
            
            # Set some rooms to different statuses for demo
            rooms = Room.query.all()
            if len(rooms) >= 5:
                rooms[1].status = RoomStatus.VACANT_DIRTY
                rooms[2].status = RoomStatus.CLEANING_IN_PROGRESS
                rooms[3].status = RoomStatus.OCCUPIED_CLEAN
                rooms[4].status = RoomStatus.OUT_OF_ORDER
                db.session.commit()
            
            print("\n" + "="*60)
            print("✅ DEMO DATA CREATED SUCCESSFULLY!")
            print("="*60)
            print("\n🔐 LOGIN CREDENTIALS:")
            print("-" * 40)
            print("🎯 SUPERVISOR LOGIN:")
            print("   📧 Email: supervisor@hotel.com")
            print("   🔑 Password: password123")
            print("\n🎯 MANAGER LOGIN:")
            print("   📧 Email: manager@hotel.com")
            print("   🔑 Password: password123")
            print("\n🎯 FRONT OFFICE LOGIN:")
            print("   📧 Email: frontoffice@hotel.com")
            print("   🔑 Password: password123")
            print("\n🎯 HOUSEKEEPING STAFF:")
            print("   📧 Email: alice@hotel.com")
            print("   🔑 Password: password123")
            print("\n🎯 MAINTENANCE:")
            print("   📧 Email: maintenance@hotel.com")
            print("   🔑 Password: password123")
            print("\n" + "="*60)
            print("🚀 NEXT STEPS:")
            print("1. Run: python run.py")
            print("2. Open: http://localhost:5000/web/auth/login")
            print("3. Login with supervisor credentials above")
            print("="*60)
            
            # Print summary
            user_count = User.query.count()
            room_count = Room.query.count()
            print(f"\n📊 SUMMARY:")
            print(f"   Users created: {user_count}")
            print(f"   Rooms created: {room_count}")
            print(f"   Hotels: 1")
            print(f"   Properties: 1")
            
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            db.session.rollback()
            raise e

if __name__ == "__main__":
    create_simple_demo()
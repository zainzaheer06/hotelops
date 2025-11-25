# ========================================
# front_office_diagnostic.py - Test your endpoints
# ========================================

import requests
import json

def test_front_office_endpoints():
    """Test all front office endpoints"""
    
    base_url = "http://127.0.0.1:5000"  # Use 127.0.0.1 instead of localhost
    
    # Test endpoints
    endpoints = [
        "/api/v1/front-office/dashboard",
        "/api/v1/front-office/rooms", 
        "/api/v1/front-office/available-rooms",
        "/api/v1/front-office/today-activity",
        "/api/v1/supervisor/notifications"  # Fixed endpoint path
    ]
    
    print("🔍 Testing Front Office API Endpoints")
    print("=" * 50)
    
    # You'll need to login first to get a session
    session = requests.Session()
    
    # Test login first
    print("1. Testing Login...")
    login_data = {
        "email": "admin@hotel.com",  # Replace with your test credentials
        "password": "admin123"
    }
    
    try:
        login_response = session.post(f"{base_url}/api/v1/auth/login", json=login_data)
        if login_response.status_code == 200:
            print("✅ Login successful")
        else:
            print(f"❌ Login failed: {login_response.status_code}")
            print(f"Response: {login_response.text}")
            return
    except Exception as e:
        print(f"❌ Login error: {e}")
        return
    
    # Test each endpoint
    for i, endpoint in enumerate(endpoints, 2):
        print(f"\n{i}. Testing {endpoint}...")
        try:
            response = session.get(f"{base_url}{endpoint}")
            
            if response.status_code == 200:
                print(f"✅ {endpoint} - SUCCESS")
                
                # Show sample data for available rooms
                if "available-rooms" in endpoint:
                    data = response.json()
                    print(f"   📊 Found {data.get('count', 0)} available rooms")
                    if data.get('available_rooms'):
                        for room in data['available_rooms'][:3]:  # Show first 3
                            print(f"      • Room {room.get('number')} - {room.get('room_type')} - {room.get('status')}")
                
                # Show sample data for all rooms
                elif endpoint.endswith('/rooms'):
                    data = response.json()
                    print(f"   📊 Found {data.get('total_rooms', 0)} total rooms")
                    if data.get('rooms'):
                        room_statuses = {}
                        for room in data['rooms']:
                            status = room.get('status')
                            room_statuses[status] = room_statuses.get(status, 0) + 1
                        
                        print("   📈 Room Status Distribution:")
                        for status, count in room_statuses.items():
                            print(f"      • {status}: {count}")
                        
            else:
                print(f"❌ {endpoint} - FAILED ({response.status_code})")
                print(f"   Error: {response.text[:200]}")
                
        except Exception as e:
            print(f"❌ {endpoint} - ERROR: {e}")
    
    print("\n" + "=" * 50)
    print("🏁 Diagnostic Complete")

def test_room_data_directly():
    """Test room data directly from database"""
    try:
        import sys
        import os
        
        # Add project root to path
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from run import app
        from app import db
        from app.models.room import Room, RoomStatus
        
        with app.app_context():
            print("\n🔍 Direct Database Room Check")
            print("=" * 40)
            
            # Get all rooms
            rooms = Room.query.all()
            print(f"📊 Total rooms in database: {len(rooms)}")
            
            if len(rooms) == 0:
                print("❌ No rooms found in database!")
                print("   You need to create some sample rooms first.")
                return
            
            # Count by status
            status_counts = {}
            for room in rooms:
                try:
                    status = str(room.status)
                    status_counts[status] = status_counts.get(status, 0) + 1
                except Exception as e:
                    status_counts['ERROR'] = status_counts.get('ERROR', 0) + 1
            
            print("\n📈 Room Status Distribution:")
            for status, count in status_counts.items():
                print(f"   • {status}: {count}")
            
            # Show first 5 rooms
            print(f"\n🏠 Sample Rooms:")
            for room in rooms[:5]:
                try:
                    print(f"   • Room {room.number} - Floor {room.floor} - Type: {room.room_type} - Status: {room.status}")
                except Exception as e:
                    print(f"   • Room {room.id} - ERROR: {e}")
            
            # Check for available rooms
            available = [r for r in rooms if 'VACANT_CLEAN' in str(r.status)]
            print(f"\n✅ Available rooms (vacant_clean): {len(available)}")
            
            if len(available) > 0:
                print("✅ Good! You have available rooms for booking.")
                print("   Sample available rooms:")
                for room in available[:3]:
                    print(f"      • Room {room.number} - {room.room_type} - {room.status}")
            else:
                print("⚠️  No rooms with 'vacant_clean' status found!")
                print("   This is why the room assignment dropdown is empty.")
                
                # Show how to fix
                print("\n🔧 To fix this, run:")
                print("   python fix_database.py")
                print("   OR manually update room statuses in your database")
            
    except Exception as e:
        print(f"❌ Database check error: {e}")

def create_sample_rooms():
    """Create sample rooms for testing"""
    try:
        import sys
        import os
        
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        
        from run import app
        from app import db
        from app.models.room import Room, RoomStatus, RoomType
        
        with app.app_context():
            print("\n🏗️  Creating Sample Rooms")
            print("=" * 30)
            
            # Check if rooms already exist
            existing_rooms = Room.query.count()
            if existing_rooms > 0:
                print(f"ℹ️  {existing_rooms} rooms already exist. Skipping creation.")
                return
            
            # Create sample rooms
            sample_rooms = [
                {"number": "101", "floor": 1, "room_type": RoomType.STANDARD, "status": RoomStatus.VACANT_CLEAN},
                {"number": "102", "floor": 1, "room_type": RoomType.STANDARD, "status": RoomStatus.VACANT_CLEAN},
                {"number": "103", "floor": 1, "room_type": RoomType.DELUXE, "status": RoomStatus.VACANT_CLEAN},
                {"number": "201", "floor": 2, "room_type": RoomType.DELUXE, "status": RoomStatus.OCCUPIED_CLEAN},
                {"number": "202", "floor": 2, "room_type": RoomType.SUITE, "status": RoomStatus.VACANT_CLEAN},
                {"number": "301", "floor": 3, "room_type": RoomType.SUITE, "status": RoomStatus.VACANT_DIRTY},
            ]
            
            created_count = 0
            for room_data in sample_rooms:
                try:
                    room = Room(
                        property_id=1,  # Assuming property_id = 1
                        number=room_data["number"],
                        floor=room_data["floor"],
                        room_type=room_data["room_type"],
                        status=room_data["status"],
                        max_occupancy=2
                    )
                    db.session.add(room)
                    created_count += 1
                    print(f"✅ Created Room {room_data['number']}")
                except Exception as e:
                    print(f"❌ Failed to create Room {room_data['number']}: {e}")
            
            db.session.commit()
            print(f"\n🎉 Created {created_count} sample rooms successfully!")
            
    except Exception as e:
        print(f"❌ Sample room creation error: {e}")

if __name__ == "__main__":
    print("🏨 Front Office Diagnostic Tool")
    print("=" * 50)
    
    # Test database first
    test_room_data_directly()
    
    # Ask if user wants to create sample rooms
    if input("\nDo you want to create sample rooms? (y/N): ").lower() == 'y':
        create_sample_rooms()
        test_room_data_directly()  # Show updated status
    
    # Ask if user wants to test API endpoints
    if input("\nDo you want to test API endpoints? (y/N): ").lower() == 'y':
        test_front_office_endpoints()
    
    print("\n✅ Diagnostic complete!")
# ========================================
# Check Database Data Script
# Save as: check_data.py and run to see what's in your database
# ========================================

from app import create_app, db
from app.models.user import User, UserRole, Guest
from app.models.room import Room
from app.models.guest_request import GuestRequest

def check_database_data():
    """Check what data exists in the database"""
    app = create_app()
    
    with app.app_context():
        print("🔍 Checking database data...\n")
        
        # Check users
        users = User.query.all()
        print(f"👥 Users ({len(users)}):")
        for user in users:
            print(f"  • {user.first_name} {user.last_name} ({user.email}) - {user.role.name if hasattr(user.role, 'name') else user.role}")
        
        # Check rooms
        rooms = Room.query.all()
        print(f"\n🏨 Rooms ({len(rooms)}):")
        for room in rooms:
            status = room.status.name if hasattr(room.status, 'name') else room.status
            print(f"  • Room {room.number} (Floor {room.floor}) - {status}")
        
        # Check guests
        guests = Guest.query.all()
        print(f"\n🎭 Guests ({len(guests)}):")
        for guest in guests:
            room_num = guest.room.number if guest.room else "No room"
            print(f"  • {guest.user.first_name} {guest.user.last_name} - Room {room_num} ({guest.booking_reference})")
        
        # Check guest requests
        requests = GuestRequest.query.all()
        print(f"\n📝 Guest Requests ({len(requests)}):")
        for req in requests:
            status = req.status.name if hasattr(req.status, 'name') else req.status
            room_num = req.room.number if req.room else "N/A"
            guest_name = f"{req.guest.user.first_name} {req.guest.user.last_name}" if req.guest and req.guest.user else "Unknown"
            print(f"  • {req.title} - Room {room_num} ({guest_name}) - {status}")
        
        print(f"\n📊 Summary:")
        print(f"  Total Users: {len(users)}")
        print(f"  Total Rooms: {len(rooms)}")
        print(f"  Total Guests: {len(guests)}")
        print(f"  Total Requests: {len(requests)}")
        
        if len(requests) == 0:
            print("\n⚠️  No guest requests found!")
            print("This is why your guest requests page is empty.")
            print("Run the create_sample_data.py script to add test data.")

if __name__ == '__main__':
    check_database_data()
# ========================================
# fix_database.py - Run this script to fix your database
# ========================================

import sys
import os

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def fix_room_statuses():
    """Fix room statuses in the database"""
    try:
        from run import app  # Import your app
        from app import db
        from app.models.room import Room, RoomStatus
        
        with app.app_context():
            print("🔧 Starting room status fixes...")
            
            # Get all rooms
            rooms = Room.query.all()
            fixed_count = 0
            
            for room in rooms:
                try:
                    # Get current status as string
                    current_status = str(room.status)
                    print(f"Room {room.number} current status: {current_status}")
                    
                    # Map problematic statuses
                    status_mappings = {
                        'OCCUPIED': RoomStatus.OCCUPIED_CLEAN,
                        'RoomStatus.OCCUPIED': RoomStatus.OCCUPIED_CLEAN,
                        'VACANT': RoomStatus.VACANT_CLEAN,
                        'RoomStatus.VACANT': RoomStatus.VACANT_CLEAN,
                        'DIRTY': RoomStatus.VACANT_DIRTY,
                        'CLEAN': RoomStatus.VACANT_CLEAN,
                        'MAINTENANCE': RoomStatus.MAINTENANCE_REQUIRED,
                        'OUT_OF_ORDER': RoomStatus.OUT_OF_ORDER,
                        'OOO': RoomStatus.OUT_OF_ORDER
                    }
                    
                    # Check if status needs fixing
                    if current_status in status_mappings:
                        old_status = current_status
                        room.status = status_mappings[current_status]
                        fixed_count += 1
                        print(f"✅ Fixed room {room.number}: {old_status} -> {room.status.value}")
                    
                    # Check if status is not a valid enum value
                    elif current_status not in [status.value for status in RoomStatus]:
                        old_status = current_status
                        room.status = RoomStatus.VACANT_CLEAN  # Default
                        fixed_count += 1
                        print(f"✅ Fixed room {room.number}: {old_status} -> {room.status.value} (default)")
                    
                    else:
                        print(f"✓ Room {room.number} status OK: {current_status}")
                        
                except Exception as e:
                    print(f"❌ Error fixing room {room.id}: {str(e)}")
                    continue
            
            # Commit changes
            if fixed_count > 0:
                db.session.commit()
                print(f"\n🎉 Successfully fixed {fixed_count} room statuses!")
            else:
                print("\n✅ No room statuses needed fixing")
                
    except Exception as e:
        print(f"❌ Error during fix: {str(e)}")
        import traceback
        traceback.print_exc()

def check_room_statuses():
    """Check current room statuses without fixing"""
    try:
        from run import app
        from app import db
        from app.models.room import Room, RoomStatus
        
        with app.app_context():
            print("🔍 Checking room statuses...")
            
            rooms = Room.query.all()
            status_counts = {}
            problem_rooms = []
            
            for room in rooms:
                try:
                    current_status = str(room.status)
                    status_counts[current_status] = status_counts.get(current_status, 0) + 1
                    
                    # Check if it's a valid enum value
                    valid_statuses = [status.value for status in RoomStatus]
                    if current_status not in valid_statuses and not any(current_status.endswith(vs) for vs in valid_statuses):
                        problem_rooms.append((room.number, current_status))
                        
                except Exception as e:
                    problem_rooms.append((room.number, f"ERROR: {str(e)}"))
            
            print("\n📊 Current Status Distribution:")
            for status, count in status_counts.items():
                print(f"  {status}: {count}")
            
            if problem_rooms:
                print(f"\n⚠️  Found {len(problem_rooms)} rooms with problematic statuses:")
                for room_number, status in problem_rooms:
                    print(f"  Room {room_number}: {status}")
            else:
                print("\n✅ All room statuses look good!")
                
    except Exception as e:
        print(f"❌ Error during check: {str(e)}")

if __name__ == "__main__":
    print("=" * 50)
    print("🏨 Hotel Database Status Fixer")
    print("=" * 50)
    
    # First, check current status
    check_room_statuses()
    
    # Ask user if they want to fix
    print("\n" + "=" * 50)
    response = input("Do you want to fix the problematic statuses? (y/N): ").lower().strip()
    
    if response in ['y', 'yes']:
        print("\n🔧 Fixing room statuses...")
        fix_room_statuses()
        
        print("\n🔍 Re-checking after fixes...")
        check_room_statuses()
    else:
        print("No changes made.")
    
    print("\n✅ Done!")
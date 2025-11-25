#!/usr/bin/env python3
"""
🏨 HotelOps - Comprehensive Test Data Generator
===============================================

This script creates realistic test data for ALL models in the HotelOps system:
- Hotels & Properties
- Users (all roles)
- Staff & Guests
- Rooms & Room Assignments
- Work Orders & Updates
- Guest Requests
- Notifications
- Room Status History

Usage: python create_comprehensive_test_data.py
"""

import os
import sys
from datetime import datetime, timedelta, time
import random
import uuid
from decimal import Decimal

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run import app
from app import db
from app.models.user import User, UserRole, Staff, Guest
from app.models.hotel import Hotel, Property
from app.models.room import Room, RoomType, RoomStatus, RoomAssignment, RoomStatusHistory
from app.models.work_order import WorkOrder, WorkOrderType, WorkOrderPriority, WorkOrderStatus, WorkOrderUpdate
from app.models.guest_request import GuestRequest, RequestType, RequestStatus
from app.models.notification import Notification, NotificationType, NotificationPriority

def print_section(title):
    """Print a formatted section header"""
    print(f"\n{'='*60}")
    print(f"🏗️  {title}")
    print('='*60)

def print_status(message, emoji="✅"):
    """Print a status message"""
    print(f"{emoji} {message}")

def generate_ticket_number(prefix="WO"):
    """Generate a unique ticket number"""
    return f"{prefix}{datetime.now().strftime('%Y%m%d')}{random.randint(1000, 9999)}"

def random_date_between(start_date, end_date):
    """Generate a random date between two dates"""
    time_between = end_date - start_date
    days_between = time_between.days
    random_days = random.randrange(days_between)
    return start_date + timedelta(days=random_days)

def create_hotels_and_properties():
    """Create hotels and properties"""
    print_section("Creating Hotels & Properties")
    
    hotels_data = [
        {
            'name': 'Grand Luxe Hotel',
            'address': '123 Main Street, Downtown',
            'city': 'New York',
            'country': 'USA',
            'timezone': 'America/New_York',
            'phone': '+1-555-0101',
            'email': 'info@grandluxe.com',
            'settings': {
                'check_in_time': '15:00',
                'check_out_time': '11:00',
                'currency': 'USD',
                'tax_rate': 0.08
            }
        },
        {
            'name': 'Seaside Resort',
            'address': '456 Ocean Drive, Beachfront',
            'city': 'Miami',
            'country': 'USA',
            'timezone': 'America/New_York',
            'phone': '+1-555-0202',
            'email': 'reservations@seaside.com',
            'settings': {
                'check_in_time': '16:00',
                'check_out_time': '12:00',
                'currency': 'USD',
                'tax_rate': 0.07,
                'resort_fee': 25.00
            }
        }
    ]
    
    created_hotels = []
    for hotel_data in hotels_data:
        hotel = Hotel(**hotel_data)
        db.session.add(hotel)
        created_hotels.append(hotel)
        print_status(f"Created hotel: {hotel.name}")
    
    db.session.flush()  # Flush to get IDs
    
    # Create properties for each hotel
    properties_data = [
        # Grand Luxe Hotel properties
        {
            'hotel_id': created_hotels[0].id,
            'name': 'Main Building',
            'room_count': 150,
            'floor_count': 10,
            'property_type': 'hotel',
            'settings': {'wifi_password': 'GrandLuxe2024', 'gym_hours': '06:00-22:00'}
        },
        {
            'hotel_id': created_hotels[0].id,
            'name': 'Executive Tower',
            'room_count': 75,
            'floor_count': 15,
            'property_type': 'tower',
            'settings': {'wifi_password': 'Executive2024', 'concierge_available': True}
        },
        # Seaside Resort properties
        {
            'hotel_id': created_hotels[1].id,
            'name': 'Ocean View Resort',
            'room_count': 200,
            'floor_count': 8,
            'property_type': 'resort',
            'settings': {'beach_access': True, 'spa_hours': '08:00-20:00'}
        }
    ]
    
    created_properties = []
    for prop_data in properties_data:
        property_obj = Property(**prop_data)
        db.session.add(property_obj)
        created_properties.append(property_obj)
        print_status(f"Created property: {property_obj.name}")
    
    db.session.commit()
    return created_hotels, created_properties

def create_users_all_roles(properties):
    """Create users for all roles"""
    print_section("Creating Users (All Roles)")
    
    users_data = [
        # Management
        {'email': 'admin@hotelops.com', 'first_name': 'System', 'last_name': 'Administrator', 'role': UserRole.ADMIN, 'password': 'admin123'},
        {'email': 'manager@grandluxe.com', 'first_name': 'Sarah', 'last_name': 'Wilson', 'role': UserRole.MANAGER, 'password': 'manager123'},
        {'email': 'manager@seaside.com', 'first_name': 'Michael', 'last_name': 'Chen', 'role': UserRole.MANAGER, 'password': 'manager123'},
        
        # Supervisors
        {'email': 'housekeeping.super@grandluxe.com', 'first_name': 'Maria', 'last_name': 'Rodriguez', 'role': UserRole.HOUSEKEEPING_SUPERVISOR, 'password': 'super123'},
        {'email': 'maintenance.super@grandluxe.com', 'first_name': 'David', 'last_name': 'Brown', 'role': UserRole.MAINTENANCE_SUPERVISOR, 'password': 'super123'},
        
        # Front Office
        {'email': 'frontdesk1@grandluxe.com', 'first_name': 'Emily', 'last_name': 'Johnson', 'role': UserRole.FRONT_OFFICE, 'password': 'front123'},
        {'email': 'frontdesk2@grandluxe.com', 'first_name': 'James', 'last_name': 'Davis', 'role': UserRole.FRONT_OFFICE, 'password': 'front123'},
        {'email': 'frontdesk@seaside.com', 'first_name': 'Lisa', 'last_name': 'Anderson', 'role': UserRole.FRONT_OFFICE, 'password': 'front123'},
        
        # Housekeeping Staff
        {'email': 'alice.cleaning@grandluxe.com', 'first_name': 'Alice', 'last_name': 'Smith', 'role': UserRole.HOUSEKEEPING_STAFF, 'password': 'staff123'},
        {'email': 'bob.cleaning@grandluxe.com', 'first_name': 'Bob', 'last_name': 'Johnson', 'role': UserRole.HOUSEKEEPING_STAFF, 'password': 'staff123'},
        {'email': 'carol.cleaning@grandluxe.com', 'first_name': 'Carol', 'last_name': 'Williams', 'role': UserRole.HOUSEKEEPING_STAFF, 'password': 'staff123'},
        {'email': 'diana.cleaning@seaside.com', 'first_name': 'Diana', 'last_name': 'Miller', 'role': UserRole.HOUSEKEEPING_STAFF, 'password': 'staff123'},
        
        # Maintenance Staff
        {'email': 'john.maintenance@grandluxe.com', 'first_name': 'John', 'last_name': 'Wilson', 'role': UserRole.MAINTENANCE_STAFF, 'password': 'maint123'},
        {'email': 'mike.maintenance@grandluxe.com', 'first_name': 'Mike', 'last_name': 'Taylor', 'role': UserRole.MAINTENANCE_STAFF, 'password': 'maint123'},
        {'email': 'tom.maintenance@seaside.com', 'first_name': 'Tom', 'last_name': 'Garcia', 'role': UserRole.MAINTENANCE_STAFF, 'password': 'maint123'},
        
        # Guests
        {'email': 'john.guest@email.com', 'first_name': 'John', 'last_name': 'Doe', 'role': UserRole.GUEST, 'password': 'guest123'},
        {'email': 'jane.guest@email.com', 'first_name': 'Jane', 'last_name': 'Smith', 'role': UserRole.GUEST, 'password': 'guest123'},
        {'email': 'robert.vip@email.com', 'first_name': 'Robert', 'last_name': 'Thompson', 'role': UserRole.GUEST, 'password': 'guest123'},
        {'email': 'susan.business@email.com', 'first_name': 'Susan', 'last_name': 'Davis', 'role': UserRole.GUEST, 'password': 'guest123'},
        {'email': 'william.family@email.com', 'first_name': 'William', 'last_name': 'Brown', 'role': UserRole.GUEST, 'password': 'guest123'},
        {'email': 'linda.leisure@email.com', 'first_name': 'Linda', 'last_name': 'Johnson', 'role': UserRole.GUEST, 'password': 'guest123'},
    ]
    
    created_users = []
    for user_data in users_data:
        # Assign property_id based on email domain
        if '@grandluxe.com' in user_data['email']:
            user_data['property_id'] = properties[0].id  # Main Building
        elif '@seaside.com' in user_data['email']:
            user_data['property_id'] = properties[2].id  # Ocean View Resort
        else:
            user_data['property_id'] = properties[0].id  # Default to Main Building
        
        password = user_data.pop('password')
        user = User(**user_data)
        user.set_password(password)
        user.phone = f"+1-555-{random.randint(1000, 9999)}"
        
        db.session.add(user)
        created_users.append(user)
        print_status(f"Created user: {user.first_name} {user.last_name} ({user.role.value})")
    
    db.session.commit()
    return created_users

def create_staff_profiles(users):
    """Create staff profiles for staff users"""
    print_section("Creating Staff Profiles")
    
    departments = {
        UserRole.HOUSEKEEPING_STAFF: 'Housekeeping',
        UserRole.HOUSEKEEPING_SUPERVISOR: 'Housekeeping',
        UserRole.MAINTENANCE_STAFF: 'Maintenance',
        UserRole.MAINTENANCE_SUPERVISOR: 'Maintenance',
        UserRole.FRONT_OFFICE: 'Front Office',
        UserRole.MANAGER: 'Management'
    }
    
    skills_by_dept = {
        'Housekeeping': ['Room Cleaning', 'Laundry', 'Deep Cleaning', 'Inventory Management'],
        'Maintenance': ['Plumbing', 'Electrical', 'HVAC', 'Carpentry', 'Painting'],
        'Front Office': ['Guest Relations', 'PMS Systems', 'Billing', 'Concierge Services'],
        'Management': ['Leadership', 'Budget Management', 'Operations', 'Staff Training']
    }
    
    staff_users = [u for u in users if u.role in departments.keys()]
    created_staff = []
    
    for user in staff_users:
        department = departments[user.role]
        
        # Generate shift times
        if user.role in [UserRole.FRONT_OFFICE]:
            shifts = [
                (time(6, 0), time(14, 0)),   # Morning shift
                (time(14, 0), time(22, 0)),  # Evening shift
                (time(22, 0), time(6, 0))    # Night shift
            ]
        else:
            shifts = [
                (time(8, 0), time(16, 0)),   # Day shift
                (time(16, 0), time(0, 0))    # Evening shift
            ]
        
        shift_start, shift_end = random.choice(shifts)
        
        staff = Staff(
            user_id=user.id,
            employee_id=f"EMP{user.id:04d}",
            department=department,
            shift_start=shift_start,
            shift_end=shift_end,
            skills=random.sample(skills_by_dept[department], k=random.randint(2, 4)),
            hourly_rate=Decimal(str(random.uniform(15.0, 35.0))),
            is_available=True
        )
        
        db.session.add(staff)
        created_staff.append(staff)
        print_status(f"Created staff profile: {user.first_name} {user.last_name} - {department}")
    
    db.session.commit()
    return created_staff

def create_guest_profiles(users, rooms):
    """Create guest profiles and reservations"""
    print_section("Creating Guest Profiles & Reservations")
    
    guest_users = [u for u in users if u.role == UserRole.GUEST]
    created_guests = []
    
    preferences_options = [
        {'room_temperature': 22, 'pillow_type': 'firm', 'newspaper': 'Wall Street Journal'},
        {'room_temperature': 20, 'pillow_type': 'soft', 'minibar_preference': 'no_alcohol'},
        {'room_temperature': 24, 'wake_up_call': '07:00', 'extra_towels': True},
        {'floor_preference': 'high', 'quiet_room': True, 'late_checkout': True},
        {'room_service': 'breakfast', 'housekeeping_time': 'afternoon'},
    ]
    
    special_requests = [
        "Hypoallergenic bedding please",
        "Room near elevator",
        "Quiet room away from elevators",
        "Extra pillows and blankets",
        "Baby crib required",
        "Wheelchair accessible room",
        "Late check-out requested",
        "Early check-in if possible"
    ]
    
    for i, user in enumerate(guest_users):
        # Create check-in and check-out dates
        if i < 3:  # Currently checked in guests
            check_in = datetime.now() - timedelta(days=random.randint(1, 5))
            check_out = datetime.now() + timedelta(days=random.randint(1, 7))
            assigned_room = random.choice([r for r in rooms if r.status in [RoomStatus.OCCUPIED_CLEAN, RoomStatus.OCCUPIED_DIRTY]])
        elif i < 5:  # Future reservations
            check_in = datetime.now() + timedelta(days=random.randint(1, 30))
            check_out = check_in + timedelta(days=random.randint(2, 14))
            assigned_room = None
        else:  # Past guests
            check_out = datetime.now() - timedelta(days=random.randint(1, 30))
            check_in = check_out - timedelta(days=random.randint(2, 10))
            assigned_room = None
        
        guest = Guest(
            user_id=user.id,
            booking_reference=f"BK{datetime.now().strftime('%Y%m%d')}{random.randint(100, 999)}",
            check_in_date=check_in,
            check_out_date=check_out,
            room_id=assigned_room.id if assigned_room else None,
            preferences=random.choice(preferences_options),
            special_requests=random.choice(special_requests) if random.random() > 0.5 else None
        )
        
        db.session.add(guest)
        created_guests.append(guest)
        
        status = "Current" if assigned_room else ("Future" if check_in > datetime.now() else "Past")
        print_status(f"Created guest: {user.first_name} {user.last_name} ({status})")
    
    db.session.commit()
    return created_guests

def create_rooms(properties):
    """Create rooms for all properties"""
    print_section("Creating Rooms")
    
    room_amenities = {
        RoomType.STANDARD: ['WiFi', 'TV', 'AC', 'Private Bathroom'],
        RoomType.DELUXE: ['WiFi', 'Smart TV', 'AC', 'Private Bathroom', 'Mini Fridge', 'Coffee Maker'],
        RoomType.SUITE: ['WiFi', 'Smart TV', 'AC', 'Private Bathroom', 'Mini Fridge', 'Coffee Maker', 'Sofa', 'Work Desk'],
        RoomType.PRESIDENTIAL: ['WiFi', 'Smart TV', 'AC', 'Private Bathroom', 'Mini Fridge', 'Coffee Maker', 'Sofa', 'Work Desk', 'Balcony', 'Butler Service'],
    }
    
    occupancy_by_type = {
        RoomType.STANDARD: 2,
        RoomType.DELUXE: 3,
        RoomType.SUITE: 4,
        RoomType.PRESIDENTIAL: 6,
    }
    
    all_rooms = []
    
    for property_obj in properties:
        print_status(f"Creating rooms for {property_obj.name}")
        
        rooms_per_floor = property_obj.room_count // property_obj.floor_count
        
        for floor in range(1, property_obj.floor_count + 1):
            for room_num in range(1, rooms_per_floor + 1):
                # Determine room type based on floor and number
                if floor >= property_obj.floor_count - 1:  # Top floors
                    room_type = RoomType.SUITE if room_num % 10 < 8 else RoomType.PRESIDENTIAL
                elif floor >= property_obj.floor_count // 2:  # Middle floors
                    room_type = RoomType.DELUXE if room_num % 4 < 3 else RoomType.SUITE
                else:  # Lower floors
                    room_type = RoomType.STANDARD if room_num % 3 < 2 else RoomType.DELUXE
                
                # Generate room number
                room_number = f"{floor}{room_num:02d}"
                
                # Determine room status
                status_weights = [
                    (RoomStatus.VACANT_CLEAN, 0.4),
                    (RoomStatus.VACANT_DIRTY, 0.2),
                    (RoomStatus.OCCUPIED_CLEAN, 0.25),
                    (RoomStatus.OCCUPIED_DIRTY, 0.1),
                    (RoomStatus.MAINTENANCE_REQUIRED, 0.03),
                    (RoomStatus.OUT_OF_ORDER, 0.02),
                ]
                status = random.choices([s[0] for s in status_weights], [s[1] for s in status_weights])[0]
                
                room = Room(
                    property_id=property_obj.id,
                    number=room_number,
                    floor=floor,
                    room_type=room_type,
                    status=status,
                    max_occupancy=occupancy_by_type[room_type],
                    amenities=room_amenities[room_type],
                    last_cleaned=datetime.now() - timedelta(hours=random.randint(1, 48)) if status != RoomStatus.VACANT_DIRTY else None,
                    last_maintenance=datetime.now() - timedelta(days=random.randint(1, 30)),
                    notes=f"Room {room_number} notes" if random.random() > 0.8 else None
                )
                
                db.session.add(room)
                all_rooms.append(room)
        
        print_status(f"Created {len([r for r in all_rooms if r.property_id == property_obj.id])} rooms")
    
    db.session.commit()
    return all_rooms

def create_room_assignments(rooms, staff):
    """Create room assignments"""
    print_section("Creating Room Assignments")
    
    housekeeping_staff = [s for s in staff if s.department == 'Housekeeping']
    if not housekeeping_staff:
        print_status("No housekeeping staff found, skipping room assignments", "⚠️")
        return []
    
    # Assign rooms that need cleaning
    rooms_needing_cleaning = [r for r in rooms if r.status in [RoomStatus.VACANT_DIRTY, RoomStatus.CLEANING_IN_PROGRESS]]
    
    created_assignments = []
    for room in rooms_needing_cleaning[:20]:  # Limit to 20 assignments
        staff_member = random.choice(housekeeping_staff)
        
        assigned_time = datetime.now() - timedelta(hours=random.randint(1, 8))
        
        # Some assignments are started, some completed
        if random.random() > 0.3:  # 70% chance of being started
            started_time = assigned_time + timedelta(minutes=random.randint(15, 60))
        else:
            started_time = None
        
        if started_time and random.random() > 0.4:  # 60% of started assignments are completed
            completed_time = started_time + timedelta(minutes=random.randint(20, 90))
            assignment_status = 'completed'
            actual_duration = int((completed_time - started_time).total_seconds() / 60)
        else:
            completed_time = None
            assignment_status = 'in_progress' if started_time else 'assigned'
            actual_duration = None
        
        assignment = RoomAssignment(
            room_id=room.id,
            staff_id=staff_member.id,
            assigned_at=assigned_time,
            started_at=started_time,
            completed_at=completed_time,
            estimated_duration=random.randint(30, 60),
            actual_duration=actual_duration,
            status=assignment_status,
            notes=f"Assignment for room {room.number}" if random.random() > 0.7 else None
        )
        
        db.session.add(assignment)
        created_assignments.append(assignment)
        print_status(f"Assigned room {room.number} to {staff_member.user.first_name}")
    
    db.session.commit()
    return created_assignments

def create_work_orders(properties, users, rooms):
    """Create work orders"""
    print_section("Creating Work Orders")
    
    work_order_templates = [
        # Maintenance
        {'type': WorkOrderType.MAINTENANCE, 'title': 'Fix leaky faucet', 'description': 'Bathroom faucet in room {} is leaking continuously'},
        {'type': WorkOrderType.MAINTENANCE, 'title': 'Replace light bulb', 'description': 'Ceiling light in room {} needs bulb replacement'},
        {'type': WorkOrderType.MAINTENANCE, 'title': 'AC not cooling', 'description': 'Air conditioning unit in room {} not working properly'},
        {'type': WorkOrderType.MAINTENANCE, 'title': 'Door lock malfunction', 'description': 'Electronic door lock in room {} needs repair'},
        
        # Housekeeping
        {'type': WorkOrderType.HOUSEKEEPING, 'title': 'Deep clean carpet', 'description': 'Carpet in room {} needs deep cleaning due to stain'},
        {'type': WorkOrderType.HOUSEKEEPING, 'title': 'Replace bedding', 'description': 'Bedding in room {} needs replacement'},
        {'type': WorkOrderType.HOUSEKEEPING, 'title': 'Restock minibar', 'description': 'Minibar in room {} needs restocking'},
        
        # Guest Requests
        {'type': WorkOrderType.GUEST_REQUEST, 'title': 'Extra towels delivery', 'description': 'Guest in room {} requested additional towels'},
        {'type': WorkOrderType.GUEST_REQUEST, 'title': 'Room service setup', 'description': 'Set up room service table in room {}'},
        
        # Emergency
        {'type': WorkOrderType.EMERGENCY, 'title': 'Water leak emergency', 'description': 'Emergency water leak reported in room {}'},
        {'type': WorkOrderType.EMERGENCY, 'title': 'Power outage', 'description': 'Power outage affecting room {}'},
    ]
    
    maintenance_staff = [u for u in users if u.role in [UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR]]
    housekeeping_staff = [u for u in users if u.role in [UserRole.HOUSEKEEPING_STAFF, UserRole.HOUSEKEEPING_SUPERVISOR]]
    managers = [u for u in users if u.role == UserRole.MANAGER]
    
    created_work_orders = []
    
    for i in range(50):  # Create 50 work orders
        template = random.choice(work_order_templates)
        room = random.choice(rooms)
        property_obj = next(p for p in properties if p.id == room.property_id)
        
        # Assign appropriate staff based on work order type
        if template['type'] == WorkOrderType.MAINTENANCE:
            assigned_staff = random.choice(maintenance_staff) if maintenance_staff else None
        elif template['type'] == WorkOrderType.HOUSEKEEPING:
            assigned_staff = random.choice(housekeeping_staff) if housekeeping_staff else None
        else:
            assigned_staff = random.choice(maintenance_staff + housekeeping_staff) if maintenance_staff + housekeeping_staff else None
        
        creator = random.choice(managers) if managers else users[0]
        
        # Generate timestamps
        created_time = datetime.now() - timedelta(days=random.randint(0, 30))
        
        # Determine status and related timestamps
        if random.random() > 0.2:  # 80% chance of being assigned
            assigned_time = created_time + timedelta(minutes=random.randint(15, 120))
            wo_status = WorkOrderStatus.ASSIGNED
            
            if random.random() > 0.3:  # 70% of assigned are started
                started_time = assigned_time + timedelta(minutes=random.randint(30, 180))
                wo_status = WorkOrderStatus.IN_PROGRESS
                
                if random.random() > 0.4:  # 60% of started are completed
                    completed_time = started_time + timedelta(minutes=random.randint(30, 240))
                    wo_status = WorkOrderStatus.COMPLETED
                else:
                    completed_time = None
            else:
                started_time = None
                completed_time = None
        else:
            assigned_time = None
            started_time = None
            completed_time = None
            wo_status = WorkOrderStatus.OPEN
        
        # Set priority
        if template['type'] == WorkOrderType.EMERGENCY:
            priority = WorkOrderPriority.EMERGENCY
        else:
            priority = random.choices(
                [WorkOrderPriority.LOW, WorkOrderPriority.MEDIUM, WorkOrderPriority.HIGH, WorkOrderPriority.URGENT],
                [0.3, 0.4, 0.2, 0.1]
            )[0]
        
        work_order = WorkOrder(
            ticket_number=generate_ticket_number(),
            type=template['type'],
            priority=priority,
            status=wo_status,
            title=template['title'],
            description=template['description'].format(room.number),
            property_id=property_obj.id,
            room_id=room.id,
            created_by=creator.id,
            assigned_to=assigned_staff.id if assigned_staff else None,
            created_at=created_time,
            assigned_at=assigned_time,
            started_at=started_time,
            completed_at=completed_time,
            due_date=created_time + timedelta(days=random.randint(1, 7)),
            estimated_duration=random.randint(30, 240),
            actual_duration=int((completed_time - started_time).total_seconds() / 60) if completed_time and started_time else None,
            cost=Decimal(str(random.uniform(50.0, 500.0))) if wo_status == WorkOrderStatus.COMPLETED else None,
            materials_used=['Part A', 'Tool B'] if wo_status == WorkOrderStatus.COMPLETED and random.random() > 0.5 else None,
            resolution_notes=f"Completed work order for room {room.number}" if wo_status == WorkOrderStatus.COMPLETED else None
        )
        
        db.session.add(work_order)
        created_work_orders.append(work_order)
        print_status(f"Created work order: {work_order.title} - Room {room.number}")
    
    db.session.commit()
    return created_work_orders

def create_work_order_updates(work_orders, users):
    """Create work order updates"""
    print_section("Creating Work Order Updates")
    
    update_types = ['status_change', 'assignment_change', 'priority_change', 'comment', 'progress_update']
    comments = [
        "Work in progress",
        "Waiting for parts",
        "Additional tools needed",
        "Guest not available",
        "Completed successfully",
        "Issue more complex than expected",
        "Escalating to supervisor"
    ]
    
    created_updates = []
    
    for work_order in work_orders[:20]:  # Add updates to first 20 work orders
        num_updates = random.randint(1, 4)
        
        for i in range(num_updates):
            update_time = work_order.created_at + timedelta(minutes=random.randint(30, 480))
            updater = users[random.randint(0, len(users) - 1)]
            
            update = WorkOrderUpdate(
                work_order_id=work_order.id,
                updated_by=updater.id,
                update_type=random.choice(update_types),
                previous_value='open' if i == 0 else 'in_progress',
                new_value='in_progress' if i == 0 else 'completed',
                comment=random.choice(comments),
                created_at=update_time
            )
            
            db.session.add(update)
            created_updates.append(update)
        
        print_status(f"Added {num_updates} updates to work order {work_order.ticket_number}")
    
    db.session.commit()
    return created_updates

def create_guest_requests(guests, rooms, users):
    """Create guest requests"""
    print_section("Creating Guest Requests")
    
    request_templates = [
        {'type': RequestType.ROOM_SERVICE, 'title': 'Room Service Order', 'description': 'Please deliver dinner to room'},
        {'type': RequestType.HOUSEKEEPING, 'title': 'Extra Towels', 'description': 'Need additional towels in bathroom'},
        {'type': RequestType.MAINTENANCE, 'title': 'AC Issue', 'description': 'Air conditioning not working properly'},
        {'type': RequestType.CONCIERGE, 'title': 'Restaurant Reservation', 'description': 'Please make dinner reservation for 2'},
        {'type': RequestType.FRONT_DESK, 'title': 'Late Checkout', 'description': 'Request late checkout until 2 PM'},
        {'type': RequestType.TRANSPORT, 'title': 'Airport Transfer', 'description': 'Need taxi to airport tomorrow at 10 AM'},
        {'type': RequestType.SPA, 'title': 'Spa Appointment', 'description': 'Book massage appointment for tomorrow'},
        {'type': RequestType.COMPLAINT, 'title': 'Noise Complaint', 'description': 'Loud noise from neighboring room'},
    ]
    
    special_instructions = [
        "Please be discrete when entering",
        "Guest prefers no contact delivery",
        "Call before arriving",
        "Leave outside door",
        "Rush request",
        "VIP guest - priority service"
    ]
    
    # Get current guests only
    current_guests = [g for g in guests if g.room_id is not None]
    
    created_requests = []
    
    for i in range(30):  # Create 30 guest requests
        if not current_guests:
            break
            
        guest = random.choice(current_guests)
        template = random.choice(request_templates)
        
        # Assign to appropriate staff
        if template['type'] in [RequestType.MAINTENANCE]:
            assignee = next((u for u in users if u.role == UserRole.MAINTENANCE_STAFF), None)
        elif template['type'] in [RequestType.HOUSEKEEPING]:
            assignee = next((u for u in users if u.role == UserRole.HOUSEKEEPING_STAFF), None)
        else:
            assignee = next((u for u in users if u.role == UserRole.FRONT_OFFICE), None)
        
        created_time = datetime.now() - timedelta(hours=random.randint(1, 24))
        
        # Determine status and timestamps
        if random.random() > 0.2:  # 80% acknowledged
            acknowledged_time = created_time + timedelta(minutes=random.randint(5, 30))
            req_status = RequestStatus.ACKNOWLEDGED
            
            if random.random() > 0.4:  # 60% in progress
                started_time = acknowledged_time + timedelta(minutes=random.randint(15, 60))
                req_status = RequestStatus.IN_PROGRESS
                
                if random.random() > 0.3:  # 70% completed
                    completed_time = started_time + timedelta(minutes=random.randint(15, 120))
                    req_status = RequestStatus.COMPLETED
                    rating = random.randint(3, 5)
                    feedback = ["Excellent service!", "Very satisfied", "Good job", "Met expectations"][rating-2] if rating >= 3 else None
                else:
                    completed_time = None
                    rating = None
                    feedback = None
            else:
                started_time = None
                completed_time = None
                rating = None
                feedback = None
        else:
            acknowledged_time = None
            started_time = None
            completed_time = None
            req_status = RequestStatus.PENDING
            rating = None
            feedback = None
        
        request = GuestRequest(
            request_number=generate_ticket_number("GR"),
            guest_id=guest.id,
            room_id=guest.room_id,
            type=template['type'],
            status=req_status,
            title=template['title'],
            description=template['description'],
            special_instructions=random.choice(special_instructions) if random.random() > 0.6 else None,
            assigned_to=assignee.id if assignee else None,
            department=assignee.staff_profile[0].department if assignee and hasattr(assignee, 'staff_profile') and assignee.staff_profile else None,
            created_at=created_time,
            acknowledged_at=acknowledged_time,
            started_at=started_time,
            completed_at=completed_time,
            requested_for=created_time + timedelta(hours=random.randint(1, 6)),
            guest_rating=rating,
            guest_feedback=feedback,
            staff_notes=f"Handled request for room {guest.room.number}" if req_status == RequestStatus.COMPLETED else None
        )
        
        db.session.add(request)
        created_requests.append(request)
        print_status(f"Created guest request: {request.title} - Room {guest.room.number}")
    
    db.session.commit()
    return created_requests

def create_notifications(users, work_orders, guest_requests):
    """Create notifications"""
    print_section("Creating Notifications")
    
    notification_templates = [
        {'type': NotificationType.WORK_ORDER_ASSIGNED, 'priority': NotificationPriority.MEDIUM},
        {'type': NotificationType.WORK_ORDER_COMPLETED, 'priority': NotificationPriority.LOW},
        {'type': NotificationType.GUEST_REQUEST, 'priority': NotificationPriority.HIGH},
        {'type': NotificationType.ROOM_READY, 'priority': NotificationPriority.MEDIUM},
        {'type': NotificationType.MAINTENANCE_REQUIRED, 'priority': NotificationPriority.HIGH},
        {'type': NotificationType.EMERGENCY, 'priority': NotificationPriority.URGENT},
        {'type': NotificationType.SHIFT_REMINDER, 'priority': NotificationPriority.LOW},
        {'type': NotificationType.GENERAL, 'priority': NotificationPriority.MEDIUM},
    ]
    
    created_notifications = []
    
    # Create notifications for work orders
    for wo in work_orders[:10]:
        if wo.assigned_to:
            user = next((u for u in users if u.id == wo.assigned_to), None)
            if user:
                notification = Notification(
                    user_id=user.id,
                    type=NotificationType.WORK_ORDER_ASSIGNED,
                    priority=NotificationPriority.HIGH if wo.priority == WorkOrderPriority.URGENT else NotificationPriority.MEDIUM,
                    title=f"Work Order Assigned: {wo.ticket_number}",
                    message=f"You have been assigned work order {wo.ticket_number}: {wo.title}",
                    data={'work_order_id': wo.id, 'room_number': wo.room.number if wo.room else None},
                    is_read=random.random() > 0.3,  # 70% unread
                    read_at=datetime.now() - timedelta(minutes=random.randint(10, 180)) if random.random() > 0.7 else None,
                    created_at=wo.assigned_at or wo.created_at
                )
                db.session.add(notification)
                created_notifications.append(notification)
                print_status(f"Created notification for work order {wo.ticket_number}")
    
    # Create notifications for guest requests
    for gr in guest_requests[:15]:
        if gr.assigned_to:
            user = next((u for u in users if u.id == gr.assigned_to), None)
            if user:
                notification = Notification(
                    user_id=user.id,
                    type=NotificationType.GUEST_REQUEST,
                    priority=NotificationPriority.HIGH,
                    title=f"Guest Request: {gr.request_number}",
                    message=f"New guest request from Room {gr.room.number}: {gr.title}",
                    data={'guest_request_id': gr.id, 'room_number': gr.room.number},
                    is_read=random.random() > 0.4,  # 60% unread
                    read_at=datetime.now() - timedelta(minutes=random.randint(5, 120)) if random.random() > 0.6 else None,
                    created_at=gr.created_at
                )
                db.session.add(notification)
                created_notifications.append(notification)
                print_status(f"Created notification for guest request {gr.request_number}")
    
    # Create general notifications
    for user in users[:10]:  # Send general notifications to first 10 users
        general_messages = [
            "Welcome to HotelOps! Your account has been activated.",
            "System maintenance scheduled for tonight 2-4 AM.",
            "New policy update: Please review the updated procedures.",
            "Staff meeting scheduled for tomorrow at 10 AM.",
            "Hotel WiFi password has been updated.",
            "Emergency contact information updated.",
            "New training materials available in the portal."
        ]
        
        message = random.choice(general_messages)
        notification = Notification(
            user_id=user.id,
            type=NotificationType.GENERAL,
            priority=NotificationPriority.MEDIUM,
            title="System Notification",
            message=message,
            data={'category': 'general'},
            is_read=random.random() > 0.5,  # 50% unread
            read_at=datetime.now() - timedelta(hours=random.randint(1, 24)) if random.random() > 0.5 else None,
            created_at=datetime.now() - timedelta(hours=random.randint(1, 72))
        )
        db.session.add(notification)
        created_notifications.append(notification)
    
    print_status(f"Created {len(created_notifications)} general notifications")
    
    db.session.commit()
    return created_notifications

def create_room_status_history(rooms, users):
    """Create room status history"""
    print_section("Creating Room Status History")
    
    created_history = []
    
    for room in rooms[:30]:  # Create history for first 30 rooms
        num_changes = random.randint(2, 5)
        
        for i in range(num_changes):
            change_time = datetime.now() - timedelta(days=random.randint(1, 30))
            
            # Simulate realistic status transitions
            if i == 0:
                previous_status = RoomStatus.VACANT_CLEAN
                new_status = random.choice([RoomStatus.OCCUPIED_CLEAN, RoomStatus.MAINTENANCE_REQUIRED])
            elif i == num_changes - 1:
                previous_status = random.choice([RoomStatus.OCCUPIED_DIRTY, RoomStatus.VACANT_DIRTY])
                new_status = room.status  # Current status
            else:
                status_transitions = [
                    (RoomStatus.VACANT_CLEAN, RoomStatus.OCCUPIED_CLEAN),
                    (RoomStatus.OCCUPIED_CLEAN, RoomStatus.OCCUPIED_DIRTY),
                    (RoomStatus.OCCUPIED_DIRTY, RoomStatus.VACANT_DIRTY),
                    (RoomStatus.VACANT_DIRTY, RoomStatus.CLEANING_IN_PROGRESS),
                    (RoomStatus.CLEANING_IN_PROGRESS, RoomStatus.VACANT_CLEAN),
                ]
                previous_status, new_status = random.choice(status_transitions)
            
            reasons = [
                "Guest checked in",
                "Guest checked out",
                "Housekeeping completed",
                "Maintenance required",
                "Routine cleaning",
                "Guest complaint",
                "System update"
            ]
            
            changer = random.choice(users)
            
            history = RoomStatusHistory(
                room_id=room.id,
                previous_status=previous_status,
                new_status=new_status,
                changed_by=changer.id,
                changed_at=change_time,
                reason=random.choice(reasons)
            )
            
            db.session.add(history)
            created_history.append(history)
        
        print_status(f"Created {num_changes} status changes for room {room.number}")
    
    db.session.commit()
    return created_history

def create_comprehensive_test_data():
    """Main function to create all test data"""
    print_section("🏨 HotelOps Comprehensive Test Data Generator")
    print("This will create realistic test data for ALL models in the system.")
    
    try:
        with app.app_context():
            # Clear existing data (be careful!)
            print_section("Clearing Existing Data")
            db.drop_all()
            db.create_all()
            print_status("Database cleared and recreated")
            
            # Create data in dependency order
            hotels, properties = create_hotels_and_properties()
            users = create_users_all_roles(properties)
            staff = create_staff_profiles(users)
            rooms = create_rooms(properties)
            guests = create_guest_profiles(users, rooms)
            assignments = create_room_assignments(rooms, staff)
            work_orders = create_work_orders(properties, users, rooms)
            work_order_updates = create_work_order_updates(work_orders, users)
            guest_requests = create_guest_requests(guests, rooms, users)
            notifications = create_notifications(users, work_orders, guest_requests)
            room_history = create_room_status_history(rooms, users)
            
            # Summary
            print_section("📊 Data Creation Summary")
            print_status(f"Hotels: {len(hotels)}")
            print_status(f"Properties: {len(properties)}")
            print_status(f"Users: {len(users)}")
            print_status(f"Staff Profiles: {len(staff)}")
            print_status(f"Guest Profiles: {len(guests)}")
            print_status(f"Rooms: {len(rooms)}")
            print_status(f"Room Assignments: {len(assignments)}")
            print_status(f"Work Orders: {len(work_orders)}")
            print_status(f"Work Order Updates: {len(work_order_updates)}")
            print_status(f"Guest Requests: {len(guest_requests)}")
            print_status(f"Notifications: {len(notifications)}")
            print_status(f"Room Status History: {len(room_history)}")
            
            print_section("🎉 Test Data Creation Complete!")
            print("You can now test all features of the HotelOps system with realistic data.")
            print("\n📝 Sample Login Credentials:")
            print("Admin: admin@hotelops.com / admin123")
            print("Manager: manager@grandluxe.com / manager123")
            print("Front Office: frontdesk1@grandluxe.com / front123")
            print("Housekeeping: alice.cleaning@grandluxe.com / staff123")
            print("Maintenance: john.maintenance@grandluxe.com / maint123")
            '''
                Property 1 (Main Building): frontdesk1@grandluxe.com / front123
                Property 2 (Executive Tower): frontdesk2@grandluxe.com / front123
                Property 3 (Ocean View Resort): frontdesk@seaside.com / front123
            '''

            
    except Exception as e:
        print_status(f"Error creating test data: {str(e)}", "❌")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = create_comprehensive_test_data()
    sys.exit(0 if success else 1)

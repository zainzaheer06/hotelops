#!/usr/bin/env python3
"""
Script to check for existing front office users and create one if none exists.
Run this script from your project root directory.
"""

import sys
import os
from datetime import datetime, time

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models.user import User, UserRole, Staff
from app.models.hotel import Property

def check_front_office_users():
    """Check if any front office users exist"""
    front_office_users = User.query.filter_by(
        role=UserRole.FRONT_OFFICE,
        is_active=True
    ).all()
    
    print(f"Found {len(front_office_users)} active front office users:")
    for user in front_office_users:
        print(f"  - {user.first_name} {user.last_name} ({user.email}) - Property ID: {user.property_id}")
    
    return front_office_users

def get_available_properties():
    """Get list of available properties"""
    properties = Property.query.all()
    print(f"\nAvailable properties:")
    for prop in properties:
        print(f"  - ID: {prop.id}, Name: {prop.name}")
    return properties

def create_front_office_user():
    """Create a new front office user"""
    print("\n" + "="*50)
    print("CREATING NEW FRONT OFFICE USER")
    print("="*50)
    
    # Get properties
    properties = get_available_properties()
    
    if not properties:
        print("❌ No properties found! Please create a property first.")
        return None
    
    # Get user input
    print("\nEnter details for the new front office user:")
    first_name = input("First Name: ").strip()
    last_name = input("Last Name: ").strip()
    email = input("Email: ").strip().lower()
    phone = input("Phone (optional): ").strip() or None
    
    # Validate email uniqueness
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        print(f"❌ User with email {email} already exists!")
        return None
    
    # Get property selection
    if len(properties) == 1:
        selected_property = properties[0]
        print(f"Using property: {selected_property.name}")
    else:
        print("\nSelect a property:")
        for i, prop in enumerate(properties, 1):
            print(f"{i}. {prop.name} (ID: {prop.id})")
        
        while True:
            try:
                choice = int(input("Enter property number: "))
                if 1 <= choice <= len(properties):
                    selected_property = properties[choice - 1]
                    break
                else:
                    print("Invalid choice. Please try again.")
            except ValueError:
                print("Please enter a valid number.")
    
    # Get password
    import getpass
    password = getpass.getpass("Password: ")
    confirm_password = getpass.getpass("Confirm Password: ")
    
    if password != confirm_password:
        print("❌ Passwords don't match!")
        return None
    
    if len(password) < 8:
        print("❌ Password must be at least 8 characters long!")
        return None
    
    try:
        # Create the user
        user = User(
            email=email,
            first_name=first_name,
            last_name=last_name,
            phone=phone,
            role=UserRole.FRONT_OFFICE,
            property_id=selected_property.id,
            is_active=True
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.flush()  # Get the user ID
        
        # Create staff profile for front office user
        employee_id = f"FO{datetime.now().strftime('%Y%m%d')}{user.id:03d}"
        
        staff = Staff(
            user_id=user.id,
            employee_id=employee_id,
            department="Front Office",
            shift_start=time(6, 0),   # 6:00 AM
            shift_end=time(22, 0),    # 10:00 PM
            skills=["Guest Services", "Check-in/Check-out", "Reservation Management", "Customer Service"],
            is_available=True
        )
        
        db.session.add(staff)
        db.session.commit()
        
        print("\n✅ Front office user created successfully!")
        print(f"   Name: {user.first_name} {user.last_name}")
        print(f"   Email: {user.email}")
        print(f"   Employee ID: {staff.employee_id}")
        print(f"   Property: {selected_property.name}")
        print(f"   Role: {user.role.value}")
        
        return user
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error creating user: {str(e)}")
        return None

def create_default_front_office_user():
    """Create a default front office user for testing"""
    print("\n" + "="*50)
    print("CREATING DEFAULT FRONT OFFICE USER")
    print("="*50)
    
    # Get first available property
    property = Property.query.first()
    if not property:
        print("❌ No properties found! Please create a property first.")
        return None
    
    # Check if default user already exists
    existing_user = User.query.filter_by(email='frontoffice@hotel.com').first()
    if existing_user:
        print(f"❌ Default front office user already exists: {existing_user.email}")
        return existing_user
    
    try:
        # Create default user
        user = User(
            email='frontoffice@hotel.com',
            first_name='Front',
            last_name='Office',
            phone='+1-555-0123',
            role=UserRole.FRONT_OFFICE,
            property_id=property.id,
            is_active=True
        )
        user.set_password('frontoffice123')  # Default password
        
        db.session.add(user)
        db.session.flush()
        
        # Create staff profile
        employee_id = f"FO{datetime.now().strftime('%Y%m%d')}{user.id:03d}"
        
        staff = Staff(
            user_id=user.id,
            employee_id=employee_id,
            department="Front Office",
            shift_start=time(6, 0),
            shift_end=time(22, 0),
            skills=["Guest Services", "Check-in/Check-out", "Reservation Management", "Customer Service"],
            is_available=True
        )
        
        db.session.add(staff)
        db.session.commit()
        
        print("\n✅ Default front office user created successfully!")
        print(f"   Email: {user.email}")
        print(f"   Password: frontoffice123")
        print(f"   Employee ID: {staff.employee_id}")
        print(f"   Property: {property.name}")
        print("\n⚠️  IMPORTANT: Please change the default password after first login!")
        
        return user
        
    except Exception as e:
        db.session.rollback()
        print(f"❌ Error creating default user: {str(e)}")
        return None

def main():
    """Main function"""
    print("="*60)
    print("FRONT OFFICE USER CHECK & CREATION SCRIPT")
    print("="*60)
    
    # Create Flask app context
    app = create_app()
    
    with app.app_context():
        try:
            # Check existing front office users
            existing_users = check_front_office_users()
            
            if existing_users:
                print(f"\n✅ Found {len(existing_users)} front office user(s). No action needed.")
                
                # Ask if user wants to create another one
                create_another = input("\nDo you want to create another front office user? (y/N): ").strip().lower()
                if create_another in ['y', 'yes']:
                    create_front_office_user()
            else:
                print("\n❌ No front office users found!")
                print("\nChoose an option:")
                print("1. Create a new front office user (interactive)")
                print("2. Create a default front office user (for testing)")
                print("3. Exit")
                
                while True:
                    choice = input("\nEnter your choice (1-3): ").strip()
                    
                    if choice == '1':
                        create_front_office_user()
                        break
                    elif choice == '2':
                        create_default_front_office_user()
                        break
                    elif choice == '3':
                        print("Exiting...")
                        break
                    else:
                        print("Invalid choice. Please enter 1, 2, or 3.")
            
        except Exception as e:
            print(f"❌ Error: {str(e)}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    main()
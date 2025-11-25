#!/usr/bin/env python3
"""
Quick script to check guest requests in the database
"""

import os
import sys
from datetime import datetime

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run import app
from app import db
from app.models.guest_request import GuestRequest, RequestStatus
from app.models.user import User, Guest
from app.models.room import Room

def check_guest_requests():
    """Check all guest requests in the database"""
    
    with app.app_context():
        print("🔍 Checking Guest Requests in Database")
        print("=" * 60)
        
        # Get all guest requests
        requests = GuestRequest.query.order_by(GuestRequest.created_at.desc()).all()
        
        if not requests:
            print("❌ No guest requests found in database!")
            print("\nPossible issues:")
            print("1. Guest request creation failed")
            print("2. Database connection issue")
            print("3. Mobile app not connected to correct API")
            return
        
        print(f"✅ Found {len(requests)} guest requests:")
        print("-" * 60)
        
        for req in requests:
            guest_user = User.query.join(Guest).filter(Guest.id == req.guest_id).first()
            room = Room.query.get(req.room_id)
            
            print(f"📋 Request: {req.request_number}")
            print(f"   Guest: {guest_user.first_name} {guest_user.last_name} ({guest_user.email})")
            print(f"   Room: {room.number if room else 'No room'}")
            print(f"   Type: {req.type.value}")
            print(f"   Status: {req.status.value}")
            print(f"   Title: {req.title}")
            print(f"   Created: {req.created_at}")
            print(f"   Assigned to: {req.assigned_to}")
            print("-" * 60)
        
        # Check the most recent request
        latest_request = requests[0] if requests else None
        if latest_request:
            print(f"\n🔍 Latest Request Details:")
            print(f"   ID: {latest_request.id}")
            print(f"   Guest ID: {latest_request.guest_id}")
            print(f"   Room ID: {latest_request.room_id}")
            print(f"   Property: {latest_request.room.property_id if latest_request.room else 'None'}")
            
            # Check if the request should be visible to front office
            if latest_request.room:
                property_id = latest_request.room.property_id
                front_office_users = User.query.filter(
                    User.role.in_(['front_office', 'manager']),
                    User.property_id == property_id
                ).all()
                
                print(f"\n👥 Front Office Staff for Property {property_id}:")
                for user in front_office_users:
                    print(f"   - {user.first_name} {user.last_name} ({user.email})")
                
                if not front_office_users:
                    print("❌ No front office staff found for this property!")
            
        # Check for recent requests
        recent_requests = GuestRequest.query.filter(
            GuestRequest.created_at >= datetime.now().replace(hour=0, minute=0, second=0)
        ).count()
        
        print(f"\n📅 Requests created today: {recent_requests}")
        
        # Check pending requests
        pending_requests = GuestRequest.query.filter(
            GuestRequest.status.in_([RequestStatus.PENDING, RequestStatus.ACKNOWLEDGED])
        ).count()
        
        print(f"⏳ Pending requests: {pending_requests}")

if __name__ == "__main__":
    check_guest_requests()

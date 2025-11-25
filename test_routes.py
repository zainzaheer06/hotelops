#!/usr/bin/env python3
"""
Quick test to check Flask routes and debug guest requests
"""

import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from run import app

def test_routes():
    """Test if routes are registered"""
    print("🔍 Testing Flask Routes")
    print("=" * 50)
    
    with app.app_context():
        print("🌐 All maintenance routes:")
        for rule in app.url_map.iter_rules():
            if 'maintenance' in str(rule):
                print(f"  {rule.methods} {rule}")
        
        print(f"\n📊 Total routes: {len(list(app.url_map.iter_rules()))}")
        
        # Check if guest-requests route exists
        guest_requests_routes = [rule for rule in app.url_map.iter_rules() if 'guest-requests' in str(rule)]
        print(f"\n🎯 Guest requests routes found: {len(guest_requests_routes)}")
        for route in guest_requests_routes:
            print(f"  {route.methods} {route}")

if __name__ == "__main__":
    test_routes()

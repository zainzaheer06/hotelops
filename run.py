import os
import sys
from app import create_app, db, socketio
from app.models import *

# Environment configuration
ENV = os.getenv('FLASK_ENV', 'development')
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', 5000))
DEBUG = ENV == 'development'

def setup_async_mode():
    """Setup the best available async mode"""
    async_modes = ['eventlet', 'gevent', 'threading']
    
    for mode in async_modes:
        try:
            if mode == 'eventlet':
                import eventlet
                eventlet.monkey_patch()
                print(f"✅ Using {mode} for async operations")
                return mode
            elif mode == 'gevent':
                import gevent
                from gevent import monkey
                monkey.patch_all()
                print(f"✅ Using {mode} for async operations")
                return mode
            elif mode == 'threading':
                print(f"✅ Using {mode} for async operations")
                return mode
        except ImportError:
            continue
    
    print("❌ No suitable async mode found. Installing eventlet...")
    try:
        os.system("pip install eventlet")
        import eventlet
        eventlet.monkey_patch()
        print("✅ Eventlet installed and configured")
        return 'eventlet'
    except:
        print("❌ Failed to install eventlet. Using threading mode.")
        return 'threading'

# Setup async mode
ASYNC_MODE = setup_async_mode()

# Create app with proper async mode
app = create_app()

# Configure SocketIO with the detected async mode
if not hasattr(socketio, 'server'):
    # Reinitialize with proper async mode if needed
    from flask_socketio import SocketIO
    socketio.init_app(app, 
                     cors_allowed_origins="*",
                     async_mode=ASYNC_MODE,
                     logger=DEBUG,
                     engineio_logger=DEBUG)

@app.shell_context_processor
def make_shell_context():
    return {
        'db': db,
        'User': User,
        'Hotel': Hotel,
        'Property': Property,
        'Room': Room,
        'WorkOrder': WorkOrder,
        'GuestRequest': GuestRequest,
        'Notification': Notification,
        'Staff': Staff,
        'Guest': Guest
    }

@app.errorhandler(404)
def not_found_error(error):
    return {'error': 'Not found'}, 404

@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return {'error': 'Internal server error'}, 500

# SocketIO handlers are now defined in app/__init__.py
# Removed duplicate handlers from here to avoid conflicts

def initialize_database():
    """Initialize database tables and seed data if needed"""
    try:
        with app.app_context():
            # Create all tables
            db.create_all()
            
            # Check if we need to seed initial data
            if User.query.count() == 0:
                print("🌱 Seeding initial data...")
                # Add your initial data seeding logic here
                # create_admin_user()
                # create_sample_hotel()
                db.session.commit()
                print("✅ Initial data seeded")
            
            print("✅ Database initialized successfully")
            return True
    except Exception as e:
        print(f"❌ Database initialization error: {e}")
        return False

def print_server_info():
    """Print server startup information"""
    print("🏨 HotelOps AI Server")
    print("=" * 60)
    print(f"🌐 Environment: {ENV}")
    print(f"🔧 Async Mode: {ASYNC_MODE}")
    print(f"🏠 Host: {HOST}")
    print(f"🔌 Port: {PORT}")
    print("=" * 60)
    print("📱 Available Endpoints:")
    print(f"   • Web Interface: http://localhost:{PORT}/web/auth/login")
    print(f"   • API Docs: http://localhost:{PORT}/api/v1/")
    print(f"   • Admin Panel: http://localhost:{PORT}/web/admin/dashboard")
    print(f"   • Maintenance: http://localhost:{PORT}/web/maintenance/dashboard")
    print(f"   • Supervisor: http://localhost:{PORT}/web/supervisor/dashboard")
    print("=" * 60)
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 60)

def main():
    """Main function to start the server"""
    print_server_info()
    
    # Initialize database
    if not initialize_database():
        print("❌ Failed to initialize database. Exiting...")
        sys.exit(1)
    
    try:
        # Start the server
        socketio.run(
            app,
            debug=DEBUG,
            host=HOST,
            port=PORT,
            use_reloader=False,  # Disable reloader in production
            log_output=True if DEBUG else False
        )
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except OSError as e:
        if "Address already in use" in str(e):
            print(f"❌ Port {PORT} is already in use. Try a different port:")
            print(f"   export PORT=5001 && python run.py")
        else:
            print(f"❌ Network error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Server error: {e}")
        if "eventlet" in str(e).lower():
            print("💡 Try installing eventlet: pip install eventlet")
        sys.exit(1)

if __name__ == '__main__':
    main()
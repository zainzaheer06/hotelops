from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import redis
from datetime import datetime
from app.config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
cors = CORS()
socketio = SocketIO()
mail = Mail()
limiter = Limiter(key_func=get_remote_address)
redis_client = redis.Redis()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app)
    socketio.init_app(app, cors_allowed_origins="*", async_mode='eventlet')
    mail.init_app(app)
    limiter.init_app(app)
    
    # Register blueprints
    from app.api import bp as api_bp
    app.register_blueprint(api_bp, url_prefix='/api/v1')
    
    from app.web import bp as web_bp
    app.register_blueprint(web_bp, url_prefix='/web')
    
    # Register SocketIO event handlers
    register_socketio_handlers(app)
    
    return app

def register_socketio_handlers(app):
    """Register SocketIO event handlers"""
    
    @socketio.on('connect')
    def handle_connect():
        """Handle client connection"""
        from flask import request
        print(f"🔗 Client connected: {request.sid}")
        emit('status', {
            'msg': 'Connected to HotelOps AI',
            'sid': request.sid,
            'timestamp': datetime.utcnow().isoformat()
        })

    @socketio.on('disconnect')
    def handle_disconnect(*args):
        """Handle client disconnection - Accept any number of arguments"""
        from flask import request
        reason = args[0] if args else 'Unknown'
        print(f"❌ Client disconnected: {request.sid} (Reason: {reason})")

    @socketio.on('join')
    def handle_join(data):
        """Handle joining rooms - property and user rooms"""
        from flask import request
        
        # Join property room
        property_id = data.get('property_id')
        if property_id:
            property_room = f'property_{property_id}'
            join_room(property_room)
            print(f"👥 Client {request.sid} joined property room: {property_room}")
        
        # Join user room
        user_id = data.get('userId') or data.get('user_id')
        if user_id:
            user_room = f'user_{user_id}'
            join_room(user_room)
            print(f"👤 Client {request.sid} joined user room: {user_room}")
        
        emit('status', {'msg': 'Joined rooms successfully'})

    @socketio.on('join_room')
    def handle_join_room(data):
        """Handle joining a room for role-based notifications"""
        from flask import request
        room = data.get('room')
        if room:
            join_room(room)
            emit('status', {'msg': f'Joined room: {room}'})
            print(f"👥 Client {request.sid} joined room: {room}")

    @socketio.on('leave_room')
    def handle_leave_room(data):
        """Handle leaving a room"""
        from flask import request
        room = data.get('room')
        if room:
            leave_room(room)
            emit('status', {'msg': f'Left room: {room}'})
            print(f"👋 Client {request.sid} left room: {room}")

    @socketio.on('notification_read')
    def handle_notification_read(data):
        """Handle marking notification as read"""
        notification_id = data.get('notification_id')
        if notification_id:
            try:
                # Import here to avoid circular imports
                from app.models import Notification
                notification = Notification.query.get(notification_id)
                if notification:
                    notification.is_read = True
                    db.session.commit()
                    emit('notification_updated', {
                        'notification_id': notification_id, 
                        'status': 'read'
                    })
            except Exception as e:
                print(f"Error updating notification: {e}")

    @socketio.on('work_order_update')
    def handle_work_order_update(data):
        """Handle work order status updates"""
        work_order_id = data.get('work_order_id')
        status = data.get('status')
        
        if work_order_id and status:
            try:
                # Import here to avoid circular imports
                from app.models import WorkOrder
                work_order = WorkOrder.query.get(work_order_id)
                if work_order:
                    work_order.status = status
                    work_order.updated_at = datetime.utcnow()
                    db.session.commit()
                    
                    # Broadcast to relevant users
                    broadcast_data = {
                        'work_order_id': work_order_id,
                        'status': status,
                        'room_number': work_order.room.number if work_order.room else None,
                        'timestamp': datetime.utcnow().isoformat()
                    }
                    
                    # Broadcast to maintenance staff and supervisors
                    socketio.emit('work_order_status_changed', broadcast_data, room='maintenance')
                    socketio.emit('work_order_status_changed', broadcast_data, room='supervisors')
                    
            except Exception as e:
                print(f"Error updating work order: {e}")
                emit('error', {'msg': 'Failed to update work order'})

    @socketio.on('room_assignment_update')
    def handle_room_assignment_update(data):
        """Handle room assignment updates"""
        assignment_data = data.get('assignment')
        if assignment_data:
            # Broadcast to supervisors and assigned staff
            socketio.emit('room_assignment_changed', {
                'assignment': assignment_data,
                'timestamp': datetime.utcnow().isoformat()
            }, room='supervisors')

    @socketio.on('guest_request')
    def handle_guest_request(data):
        """Handle new guest requests"""
        request_data = data.get('request')
        if request_data:
            try:
                # Import here to avoid circular imports
                from app.models import GuestRequest
                guest_request = GuestRequest(
                    guest_id=request_data.get('guest_id'),
                    room_id=request_data.get('room_id'),
                    request_type=request_data.get('type'),
                    description=request_data.get('description'),
                    priority=request_data.get('priority', 'normal'),
                    status='pending'
                )
                db.session.add(guest_request)
                db.session.commit()
                
                # Broadcast to relevant staff
                broadcast_data = {
                    'request_id': guest_request.id,
                    'room_number': guest_request.room.number if guest_request.room else None,
                    'type': guest_request.request_type,
                    'priority': guest_request.priority,
                    'timestamp': datetime.utcnow().isoformat()
                }
                
                # Broadcast based on request type
                room_target = 'housekeeping' if request_data.get('type') in ['cleaning', 'towels', 'amenities'] else 'maintenance'
                socketio.emit('new_guest_request', broadcast_data, room=room_target)
                socketio.emit('new_guest_request', broadcast_data, room='supervisors')
                
            except Exception as e:
                print(f"Error handling guest request: {e}")
                emit('error', {'msg': 'Failed to process guest request'})

    @socketio.on('ping')
    def handle_ping():
        """Handle ping for connection testing"""
        emit('pong', {'timestamp': datetime.utcnow().isoformat()})

    @socketio.on_error_default
    def default_error_handler(e):
        """Handle SocketIO errors"""
        from flask import request
        print(f"❌ SocketIO Error from {request.sid}: {e}")
        try:
            emit('error', {'msg': 'An error occurred', 'error': str(e)})
        except:
            # Sometimes emit fails during error handling
            pass

# Utility functions for broadcasting (can be called from other parts of the app)
def broadcast_notification(notification_data, room=None):
    """Broadcast notification to specific room or all clients"""
    if room:
        socketio.emit('new_notification', notification_data, room=room)
    else:
        socketio.emit('new_notification', notification_data)

def broadcast_work_order_update(work_order_id, status, room_number=None):
    """Broadcast work order status change"""
    broadcast_data = {
        'work_order_id': work_order_id,
        'status': status,
        'room_number': room_number,
        'timestamp': datetime.utcnow().isoformat()
    }
    socketio.emit('work_order_status_changed', broadcast_data, room='maintenance')
    socketio.emit('work_order_status_changed', broadcast_data, room='supervisors')

def broadcast_room_assignment(assignment_data):
    """Broadcast room assignment change"""
    socketio.emit('room_assignment_changed', {
        'assignment': assignment_data,
        'timestamp': datetime.utcnow().isoformat()
    }, room='supervisors')

def broadcast_guest_request(request_data, target_room='housekeeping'):
    """Broadcast new guest request"""
    socketio.emit('new_guest_request', {
        'request': request_data,
        'timestamp': datetime.utcnow().isoformat()
    }, room=target_room)
    socketio.emit('new_guest_request', {
        'request': request_data,
        'timestamp': datetime.utcnow().isoformat()
    }, room='supervisors')
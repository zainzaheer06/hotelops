# HotelOps AI - Complete Flask Backend System

# requirements.txt
"""
Flask==2.3.3
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.5
Flask-JWT-Extended==4.5.3
Flask-CORS==4.0.0
Flask-SocketIO==5.3.6
Flask-Mail==0.9.1
Flask-Limiter==3.5.0
SQLAlchemy==2.0.23
psycopg2-binary==2.9.9
redis==5.0.1
celery==5.3.4
python-dotenv==1.0.0
bcrypt==4.1.2
Pillow==10.1.0
boto3==1.34.0
twilio==8.10.0
python-dateutil==2.8.2
marshmallow==3.20.1
webargs==8.3.0
gunicorn==21.2.0
eventlet==0.33.3
"""

# Project Structure:
"""
hotelops_backend/
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── hotel.py
│   │   ├── room.py
│   │   ├── work_order.py
│   │   ├── guest_request.py
│   │   └── notification.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── guest.py
│   │   ├── housekeeping.py
│   │   ├── supervisor.py
│   │   ├── front_office.py
│   │   ├── maintenance.py
│   │   └── common.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── notification_service.py
│   │   ├── work_order_service.py
│   │   ├── room_service.py
│   │   └── analytics_service.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── decorators.py
│   │   ├── validators.py
│   │   └── helpers.py
│   ├── templates/  # HTML files for web interfaces
│   │   ├── supervisor/
│   │   ├── front_office/
│   │   └── maintenance/
│   └── static/
├── migrations/
├── tests/
├── run.py
├── requirements.txt
└── .env
"""

# =============================================================================
# app/__init__.py
# =============================================================================

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_socketio import SocketIO
from flask_mail import Mail
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import redis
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
    
    return app

# =============================================================================
# app/config.py
# =============================================================================

import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://username:password@localhost/hotelops_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'jwt-secret-key'
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)
    
    # Redis Configuration
    REDIS_URL = os.environ.get('REDIS_URL') or 'redis://localhost:6379/0'
    
    # Mail Configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER')
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # File Upload Configuration
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER') or 'uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
    TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')
    
    # AWS Configuration
    AWS_ACCESS_KEY_ID = os.environ.get('AWS_ACCESS_KEY_ID')
    AWS_SECRET_ACCESS_KEY = os.environ.get('AWS_SECRET_ACCESS_KEY')
    AWS_S3_BUCKET = os.environ.get('AWS_S3_BUCKET')

# =============================================================================
# app/models/user.py
# =============================================================================

from app import db
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
from enum import Enum

class UserRole(Enum):
    GUEST = "guest"
    HOUSEKEEPING_STAFF = "housekeeping_staff"
    HOUSEKEEPING_SUPERVISOR = "housekeeping_supervisor"
    FRONT_OFFICE = "front_office"
    MAINTENANCE_STAFF = "maintenance_staff"
    MAINTENANCE_SUPERVISOR = "maintenance_supervisor"
    MANAGER = "manager"
    ADMIN = "admin"

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(20), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    role = db.Column(db.Enum(UserRole), nullable=False)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    last_login = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    property = db.relationship('Property', backref='users')
    staff_profile = db.relationship('Staff', backref='user', uselist=False)
    guest_profile = db.relationship('Guest', backref='user', uselist=False)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'email': self.email,
            'phone': self.phone,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'role': self.role.value,
            'property_id': self.property_id,
            'is_active': self.is_active,
            'last_login': self.last_login.isoformat() if self.last_login else None,
            'created_at': self.created_at.isoformat()
        }

class Staff(db.Model):
    __tablename__ = 'staff'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    employee_id = db.Column(db.String(50), unique=True, nullable=False)
    department = db.Column(db.String(100), nullable=False)
    shift_start = db.Column(db.Time, nullable=False)
    shift_end = db.Column(db.Time, nullable=False)
    skills = db.Column(db.JSON)  # List of skills/certifications
    hourly_rate = db.Column(db.Decimal(10, 2))
    is_available = db.Column(db.Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'employee_id': self.employee_id,
            'department': self.department,
            'shift_start': self.shift_start.isoformat(),
            'shift_end': self.shift_end.isoformat(),
            'skills': self.skills,
            'hourly_rate': float(self.hourly_rate) if self.hourly_rate else None,
            'is_available': self.is_available
        }

class Guest(db.Model):
    __tablename__ = 'guests'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    booking_reference = db.Column(db.String(100), unique=True, nullable=False)
    check_in_date = db.Column(db.DateTime, nullable=False)
    check_out_date = db.Column(db.DateTime, nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=True)
    preferences = db.Column(db.JSON)  # Guest preferences
    special_requests = db.Column(db.Text)
    
    # Relationships
    room = db.relationship('Room', backref='current_guest')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'booking_reference': self.booking_reference,
            'check_in_date': self.check_in_date.isoformat(),
            'check_out_date': self.check_out_date.isoformat(),
            'room_id': self.room_id,
            'preferences': self.preferences,
            'special_requests': self.special_requests
        }

# =============================================================================
# app/models/hotel.py
# =============================================================================

from app import db
from datetime import datetime

class Hotel(db.Model):
    __tablename__ = 'hotels'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(100), nullable=False)
    country = db.Column(db.String(100), nullable=False)
    timezone = db.Column(db.String(50), default='UTC')
    phone = db.Column(db.String(20))
    email = db.Column(db.String(120))
    settings = db.Column(db.JSON)  # Hotel-specific settings
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    properties = db.relationship('Property', backref='hotel')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'address': self.address,
            'city': self.city,
            'country': self.country,
            'timezone': self.timezone,
            'phone': self.phone,
            'email': self.email,
            'settings': self.settings
        }

class Property(db.Model):
    __tablename__ = 'properties'
    
    id = db.Column(db.Integer, primary_key=True)
    hotel_id = db.Column(db.Integer, db.ForeignKey('hotels.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    room_count = db.Column(db.Integer, nullable=False)
    floor_count = db.Column(db.Integer, nullable=False)
    property_type = db.Column(db.String(100))  # hotel, resort, apartment, etc.
    settings = db.Column(db.JSON)
    
    # Relationships
    rooms = db.relationship('Room', backref='property')
    
    def to_dict(self):
        return {
            'id': self.id,
            'hotel_id': self.hotel_id,
            'name': self.name,
            'room_count': self.room_count,
            'floor_count': self.floor_count,
            'property_type': self.property_type,
            'settings': self.settings
        }

# =============================================================================
# app/models/room.py
# =============================================================================

from app import db
from datetime import datetime
from enum import Enum

class RoomStatus(Enum):
    OCCUPIED_CLEAN = "occupied_clean"
    OCCUPIED_DIRTY = "occupied_dirty"
    VACANT_CLEAN = "vacant_clean"
    VACANT_DIRTY = "vacant_dirty"
    OUT_OF_ORDER = "out_of_order"
    CLEANING_IN_PROGRESS = "cleaning_in_progress"
    MAINTENANCE_REQUIRED = "maintenance_required"

class RoomType(Enum):
    STANDARD = "standard"
    DELUXE = "deluxe"
    SUITE = "suite"
    PRESIDENTIAL = "presidential"
    APARTMENT = "apartment"

class Room(db.Model):
    __tablename__ = 'rooms'
    
    id = db.Column(db.Integer, primary_key=True)
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    number = db.Column(db.String(20), nullable=False)
    floor = db.Column(db.Integer, nullable=False)
    room_type = db.Column(db.Enum(RoomType), nullable=False)
    status = db.Column(db.Enum(RoomStatus), default=RoomStatus.VACANT_CLEAN)
    max_occupancy = db.Column(db.Integer, default=2)
    amenities = db.Column(db.JSON)  # List of amenities
    last_cleaned = db.Column(db.DateTime)
    last_maintenance = db.Column(db.DateTime)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    assignments = db.relationship('RoomAssignment', backref='room')
    status_history = db.relationship('RoomStatusHistory', backref='room')
    
    def to_dict(self):
        return {
            'id': self.id,
            'property_id': self.property_id,
            'number': self.number,
            'floor': self.floor,
            'room_type': self.room_type.value,
            'status': self.status.value,
            'max_occupancy': self.max_occupancy,
            'amenities': self.amenities,
            'last_cleaned': self.last_cleaned.isoformat() if self.last_cleaned else None,
            'last_maintenance': self.last_maintenance.isoformat() if self.last_maintenance else None,
            'notes': self.notes
        }

class RoomAssignment(db.Model):
    __tablename__ = 'room_assignments'
    
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    staff_id = db.Column(db.Integer, db.ForeignKey('staff.id'), nullable=False)
    assigned_at = db.Column(db.DateTime, default=datetime.utcnow)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    estimated_duration = db.Column(db.Integer)  # in minutes
    actual_duration = db.Column(db.Integer)  # in minutes
    status = db.Column(db.String(50), default='assigned')
    notes = db.Column(db.Text)
    
    # Relationships
    staff = db.relationship('Staff', backref='room_assignments')
    
    def to_dict(self):
        return {
            'id': self.id,
            'room_id': self.room_id,
            'staff_id': self.staff_id,
            'assigned_at': self.assigned_at.isoformat(),
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'estimated_duration': self.estimated_duration,
            'actual_duration': self.actual_duration,
            'status': self.status,
            'notes': self.notes
        }

class RoomStatusHistory(db.Model):
    __tablename__ = 'room_status_history'
    
    id = db.Column(db.Integer, primary_key=True)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    previous_status = db.Column(db.Enum(RoomStatus))
    new_status = db.Column(db.Enum(RoomStatus), nullable=False)
    changed_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    changed_at = db.Column(db.DateTime, default=datetime.utcnow)
    reason = db.Column(db.String(200))
    
    # Relationships
    changed_by_user = db.relationship('User', backref='room_status_changes')

# =============================================================================
# app/models/work_order.py
# =============================================================================

from app import db
from datetime import datetime
from enum import Enum

class WorkOrderType(Enum):
    GUEST_REQUEST = "guest_request"
    MAINTENANCE = "maintenance"
    HOUSEKEEPING = "housekeeping"
    FRONT_OFFICE = "front_office"
    EMERGENCY = "emergency"

class WorkOrderPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"
    EMERGENCY = "emergency"

class WorkOrderStatus(Enum):
    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    PENDING = "pending"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"

class WorkOrder(db.Model):
    __tablename__ = 'work_orders'
    
    id = db.Column(db.Integer, primary_key=True)
    ticket_number = db.Column(db.String(50), unique=True, nullable=False)
    type = db.Column(db.Enum(WorkOrderType), nullable=False)
    priority = db.Column(db.Enum(WorkOrderPriority), default=WorkOrderPriority.MEDIUM)
    status = db.Column(db.Enum(WorkOrderStatus), default=WorkOrderStatus.OPEN)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    
    # Related entities
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assigned_at = db.Column(db.DateTime)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    
    # Additional fields
    estimated_duration = db.Column(db.Integer)  # in minutes
    actual_duration = db.Column(db.Integer)  # in minutes
    cost = db.Column(db.Decimal(10, 2))
    materials_used = db.Column(db.JSON)
    photos = db.Column(db.JSON)  # List of photo URLs
    resolution_notes = db.Column(db.Text)
    
    # Relationships
    property = db.relationship('Property', backref='work_orders')
    room = db.relationship('Room', backref='work_orders')
    creator = db.relationship('User', foreign_keys=[created_by], backref='created_work_orders')
    assignee = db.relationship('User', foreign_keys=[assigned_to], backref='assigned_work_orders')
    updates = db.relationship('WorkOrderUpdate', backref='work_order')
    
    def to_dict(self):
        return {
            'id': self.id,
            'ticket_number': self.ticket_number,
            'type': self.type.value,
            'priority': self.priority.value,
            'status': self.status.value,
            'title': self.title,
            'description': self.description,
            'property_id': self.property_id,
            'room_id': self.room_id,
            'created_by': self.created_by,
            'assigned_to': self.assigned_to,
            'created_at': self.created_at.isoformat(),
            'assigned_at': self.assigned_at.isoformat() if self.assigned_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'estimated_duration': self.estimated_duration,
            'actual_duration': self.actual_duration,
            'cost': float(self.cost) if self.cost else None,
            'materials_used': self.materials_used,
            'photos': self.photos,
            'resolution_notes': self.resolution_notes
        }

class WorkOrderUpdate(db.Model):
    __tablename__ = 'work_order_updates'
    
    id = db.Column(db.Integer, primary_key=True)
    work_order_id = db.Column(db.Integer, db.ForeignKey('work_orders.id'), nullable=False)
    updated_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    update_type = db.Column(db.String(50), nullable=False)  # status_change, comment, assignment, etc.
    previous_value = db.Column(db.String(200))
    new_value = db.Column(db.String(200))
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    updater = db.relationship('User', backref='work_order_updates')

# =============================================================================
# app/models/guest_request.py
# =============================================================================

from app import db
from datetime import datetime
from enum import Enum

class RequestType(Enum):
    ROOM_SERVICE = "room_service"
    HOUSEKEEPING = "housekeeping"
    MAINTENANCE = "maintenance"
    CONCIERGE = "concierge"
    FRONT_DESK = "front_desk"
    RESTAURANT = "restaurant"
    SPA = "spa"
    TRANSPORT = "transport"
    COMPLAINT = "complaint"
    OTHER = "other"

class RequestStatus(Enum):
    PENDING = "pending"
    ACKNOWLEDGED = "acknowledged"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"

class GuestRequest(db.Model):
    __tablename__ = 'guest_requests'
    
    id = db.Column(db.Integer, primary_key=True)
    request_number = db.Column(db.String(50), unique=True, nullable=False)
    guest_id = db.Column(db.Integer, db.ForeignKey('guests.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=False)
    type = db.Column(db.Enum(RequestType), nullable=False)
    status = db.Column(db.Enum(RequestStatus), default=RequestStatus.PENDING)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    special_instructions = db.Column(db.Text)
    
    # Assignment
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    department = db.Column(db.String(100))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    acknowledged_at = db.Column(db.DateTime)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    requested_for = db.Column(db.DateTime)  # When guest wants service
    
    # Feedback
    guest_rating = db.Column(db.Integer)  # 1-5 rating
    guest_feedback = db.Column(db.Text)
    staff_notes = db.Column(db.Text)
    
    # Relationships
    guest = db.relationship('Guest', backref='requests')
    room = db.relationship('Room', backref='guest_requests')
    assignee = db.relationship('User', backref='assigned_guest_requests')
    
    def to_dict(self):
        return {
            'id': self.id,
            'request_number': self.request_number,
            'guest_id': self.guest_id,
            'room_id': self.room_id,
            'type': self.type.value,
            'status': self.status.value,
            'title': self.title,
            'description': self.description,
            'special_instructions': self.special_instructions,
            'assigned_to': self.assigned_to,
            'department': self.department,
            'created_at': self.created_at.isoformat(),
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'started_at': self.started_at.isoformat() if self.started_at else None,
            'completed_at': self.completed_at.isoformat() if self.completed_at else None,
            'requested_for': self.requested_for.isoformat() if self.requested_for else None,
            'guest_rating': self.guest_rating,
            'guest_feedback': self.guest_feedback,
            'staff_notes': self.staff_notes
        }

# =============================================================================
# app/models/notification.py
# =============================================================================

from app import db
from datetime import datetime
from enum import Enum

class NotificationType(Enum):
    WORK_ORDER_ASSIGNED = "work_order_assigned"
    WORK_ORDER_COMPLETED = "work_order_completed"
    GUEST_REQUEST = "guest_request"
    ROOM_READY = "room_ready"
    MAINTENANCE_REQUIRED = "maintenance_required"
    SHIFT_REMINDER = "shift_reminder"
    EMERGENCY = "emergency"
    GENERAL = "general"

class NotificationPriority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"

class Notification(db.Model):
    __tablename__ = 'notifications'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    type = db.Column(db.Enum(NotificationType), nullable=False)
    priority = db.Column(db.Enum(NotificationPriority), default=NotificationPriority.MEDIUM)
    title = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    data = db.Column(db.JSON)  # Additional notification data
    
    # Status
    is_read = db.Column(db.Boolean, default=False)
    read_at = db.Column(db.DateTime)
    
    # Delivery methods
    send_push = db.Column(db.Boolean, default=True)
    send_email = db.Column(db.Boolean, default=False)
    send_sms = db.Column(db.Boolean, default=False)
    
    # Delivery status
    push_sent = db.Column(db.Boolean, default=False)
    email_sent = db.Column(db.Boolean, default=False)
    sms_sent = db.Column(db.Boolean, default=False)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    user = db.relationship('User', backref='notifications')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type.value,
            'priority': self.priority.value,
            'title': self.title,
            'message': self.message,
            'data': self.data,
            'is_read': self.is_read,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'created_at': self.created_at.isoformat()
        }

# =============================================================================
# app/api/__init__.py
# =============================================================================

from flask import Blueprint

bp = Blueprint('api', __name__)

from app.api import auth, guest, housekeeping, supervisor, front_office, maintenance, common

# =============================================================================
# app/api/auth.py
# =============================================================================

from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, create_access_token, create_refresh_token, get_jwt_identity
from app import db, limiter
from app.models.user import User, UserRole
from app.api import bp
from app.utils.validators import validate_email, validate_password
from app.services.auth_service import AuthService
from datetime import datetime

@bp.route('/auth/login', methods=['POST'])
@limiter.limit("5 per minute")
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        email = data['email'].lower().strip()
        password = data['password']
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        user = User.query.filter_by(email=email, is_active=True).first()
        
        if not user or not user.check_password(password):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Create tokens
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return jsonify({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Login error: {str(e)}")
        return jsonify({'error': 'Login failed'}), 500

@bp.route('/auth/register', methods=['POST'])
@limiter.limit("3 per minute")
def register():
    try:
        data = request.get_json()
        
        required_fields = ['email', 'password', 'first_name', 'last_name', 'role']
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        email = data['email'].lower().strip()
        
        if not validate_email(email):
            return jsonify({'error': 'Invalid email format'}), 400
        
        if not validate_password(data['password']):
            return jsonify({'error': 'Password must be at least 8 characters'}), 400
        
        if User.query.filter_by(email=email).first():
            return jsonify({'error': 'Email already registered'}), 409
        
        try:
            role = UserRole(data['role'])
        except ValueError:
            return jsonify({'error': 'Invalid role'}), 400
        
        user = User(
            email=email,
            first_name=data['first_name'],
            last_name=data['last_name'],
            role=role,
            phone=data.get('phone'),
            property_id=data.get('property_id')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        return jsonify({'message': 'User registered successfully', 'user': user.to_dict()}), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Registration error: {str(e)}")
        return jsonify({'error': 'Registration failed'}), 500

@bp.route('/auth/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.is_active:
            return jsonify({'error': 'User not found or inactive'}), 404
        
        access_token = create_access_token(identity=user_id)
        
        return jsonify({'access_token': access_token}), 200
        
    except Exception as e:
        current_app.logger.error(f"Token refresh error: {str(e)}")
        return jsonify({'error': 'Token refresh failed'}), 500

@bp.route('/auth/profile', methods=['GET'])
@jwt_required()
def get_profile():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        profile_data = user.to_dict()
        
        # Add role-specific data
        if user.role in [UserRole.HOUSEKEEPING_STAFF, UserRole.HOUSEKEEPING_SUPERVISOR, 
                        UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR]:
            if user.staff_profile:
                profile_data['staff_profile'] = user.staff_profile.to_dict()
        elif user.role == UserRole.GUEST:
            if user.guest_profile:
                profile_data['guest_profile'] = user.guest_profile.to_dict()
        
        return jsonify(profile_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Profile fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch profile'}), 500

# =============================================================================
# app/api/guest.py
# =============================================================================

from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestType, RequestStatus
from app.models.room import Room
from app.api import bp
from app.services.notification_service import NotificationService
from app.services.work_order_service import WorkOrderService
from datetime import datetime

@bp.route('/guest/requests', methods=['POST'])
@jwt_required()
def create_guest_request():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        guest = user.guest_profile
        if not guest:
            return jsonify({'error': 'Guest profile not found'}), 404
        
        data = request.get_json()
        required_fields = ['type', 'title', 'description']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        try:
            request_type = RequestType(data['type'])
        except ValueError:
            return jsonify({'error': 'Invalid request type'}), 400
        
        # Generate request number
        request_number = f"GR{datetime.now().strftime('%Y%m%d')}{GuestRequest.query.count() + 1:04d}"
        
        guest_request = GuestRequest(
            request_number=request_number,
            guest_id=guest.id,
            room_id=guest.room_id,
            type=request_type,
            title=data['title'],
            description=data['description'],
            special_instructions=data.get('special_instructions'),
            requested_for=datetime.fromisoformat(data['requested_for']) if data.get('requested_for') else None
        )
        
        db.session.add(guest_request)
        db.session.commit()
        
        # Auto-assign to appropriate department
        WorkOrderService.auto_assign_guest_request(guest_request)
        
        # Send notifications
        NotificationService.notify_guest_request_created(guest_request)
        
        # Emit real-time update
        socketio.emit('new_guest_request', guest_request.to_dict(), room=f"property_{guest.room.property_id}")
        
        return jsonify({
            'message': 'Request created successfully',
            'request': guest_request.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Guest request creation error: {str(e)}")
        return jsonify({'error': 'Failed to create request'}), 500

@bp.route('/guest/requests', methods=['GET'])
@jwt_required()
def get_guest_requests():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        guest = user.guest_profile
        if not guest:
            return jsonify({'error': 'Guest profile not found'}), 404
        
        requests = GuestRequest.query.filter_by(guest_id=guest.id).order_by(GuestRequest.created_at.desc()).all()
        
        return jsonify({
            'requests': [req.to_dict() for req in requests]
        }), 200
        
    except Exception as e:
        current_app.logger.error(f"Guest requests fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch requests'}), 500

@bp.route('/guest/requests/<int:request_id>/feedback', methods=['POST'])
@jwt_required()
def submit_feedback():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        guest = user.guest_profile
        request_obj = GuestRequest.query.filter_by(id=request_id, guest_id=guest.id).first()
        
        if not request_obj:
            return jsonify({'error': 'Request not found'}), 404
        
        if request_obj.status != RequestStatus.COMPLETED:
            return jsonify({'error': 'Can only rate completed requests'}), 400
        
        data = request.get_json()
        
        if not data or 'rating' not in data:
            return jsonify({'error': 'Rating required'}), 400
        
        rating = data['rating']
        if not isinstance(rating, int) or rating < 1 or rating > 5:
            return jsonify({'error': 'Rating must be between 1 and 5'}), 400
        
        request_obj.guest_rating = rating
        request_obj.guest_feedback = data.get('feedback', '')
        
        db.session.commit()
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'request': request_obj.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Feedback submission error: {str(e)}")
        return jsonify({'error': 'Failed to submit feedback'}), 500

@bp.route('/guest/services', methods=['GET'])
@jwt_required()
def get_available_services():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.GUEST:
            return jsonify({'error': 'Access denied'}), 403
        
        # Return available service types and their descriptions
        services = [
            {
                'type': RequestType.ROOM_SERVICE.value,
                'name': 'Room Service',
                'description': 'Food and beverage delivery to your room',
                'icon': 'room-service'
            },
            {
                'type': RequestType.HOUSEKEEPING.value,
                'name': 'Housekeeping',
                'description': 'Room cleaning, towels, amenities',
                'icon': 'housekeeping'
            },
            {
                'type': RequestType.MAINTENANCE.value,
                'name': 'Maintenance',
                'description': 'Technical issues, repairs',
                'icon': 'maintenance'
            },
            {
                'type': RequestType.CONCIERGE.value,
                'name': 'Concierge',
                'description': 'Local recommendations, bookings, assistance',
                'icon': 'concierge'
            },
            {
                'type': RequestType.RESTAURANT.value,
                'name': 'Restaurant',
                'description': 'Restaurant reservations',
                'icon': 'restaurant'
            },
            {
                'type': RequestType.SPA.value,
                'name': 'Spa & Wellness',
                'description': 'Spa treatments, gym access',
                'icon': 'spa'
            },
            {
                'type': RequestType.TRANSPORT.value,
                'name': 'Transportation',
                'description': 'Taxi, shuttle, car rental',
                'icon': 'transport'
            }
        ]
        
        return jsonify({'services': services}), 200
        
    except Exception as e:
        current_app.logger.error(f"Services fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch services'}), 500

# =============================================================================
# app/api/housekeeping.py
# =============================================================================

from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models.user import User, UserRole
from app.models.room import Room, RoomAssignment, RoomStatus, RoomStatusHistory
from app.models.work_order import WorkOrder
from app.api import bp
from app.services.notification_service import NotificationService
from app.services.room_service import RoomService
from datetime import datetime

@bp.route('/housekeeping/assignments', methods=['GET'])
@jwt_required()
def get_room_assignments():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_STAFF, UserRole.HOUSEKEEPING_SUPERVISOR]:
            return jsonify({'error': 'Access denied'}), 403
        
        staff = user.staff_profile
        if not staff:
            return jsonify({'error': 'Staff profile not found'}), 404
        
        # Get today's assignments
        today = datetime.now().date()
        assignments = RoomAssignment.query.filter(
            RoomAssignment.staff_id == staff.id,
            db.func.date(RoomAssignment.assigned_at) == today,
            RoomAssignment.status.in_(['assigned', 'in_progress'])
        ).join(Room).all()
        
        assignments_data = []
        for assignment in assignments:
            assignment_dict = assignment.to_dict()
            assignment_dict['room'] = assignment.room.to_dict()
            
            # Add guest information if room is occupied
            if assignment.room.current_guest:
                guest_info = assignment.room.current_guest.to_dict()
                guest_info['user'] = assignment.room.current_guest.user.to_dict()
                assignment_dict['guest'] = guest_info
            
            assignments_data.append(assignment_dict)
        
        return jsonify({'assignments': assignments_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Room assignments fetch error: {str(e)}")
        return jsonify({'error': 'Failed to fetch assignments'}), 500

@bp.route('/housekeeping/assignments/<int:assignment_id>/start', methods=['POST'])
@jwt_required()
def start_room_cleaning():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.HOUSEKEEPING_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        staff = user.staff_profile
        assignment = RoomAssignment.query.filter_by(
            id=assignment_id, 
            staff_id=staff.id
        ).first()
        
        if not assignment:
            return jsonify({'error': 'Assignment not found'}), 404
        
        if assignment.status != 'assigned':
            return jsonify({'error': 'Assignment already started or completed'}), 400
        
        # Update assignment status
        assignment.status = 'in_progress'
        assignment.started_at = datetime.utcnow()
        
        # Update room status
        room = assignment.room
        previous_status = room.status
        room.status = RoomStatus.CLEANING_IN_PROGRESS
        
        # Record status change
        status_history = RoomStatusHistory(
            room_id=room.id,
            previous_status=previous_status,
            new_status=room.status,
            changed_by=user_id,
            reason='Cleaning started'
        )
        
        db.session.add(status_history)
        db.session.commit()
        
        # Notify supervisors
        NotificationService.notify_room_cleaning_started(assignment)
        
        # Emit real-time update
        socketio.emit('room_status_updated', {
            'room_id': room.id,
            'status': room.status.value,
            'assignment_id': assignment.id
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Room cleaning started',
            'assignment': assignment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Start cleaning error: {str(e)}")
        return jsonify({'error': 'Failed to start cleaning'}), 500

@bp.route('/housekeeping/assignments/<int:assignment_id>/complete', methods=['POST'])
@jwt_required()
def complete_room_cleaning():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.HOUSEKEEPING_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        staff = user.staff_profile
        assignment = RoomAssignment.query.filter_by(
            id=assignment_id, 
            staff_id=staff.id
        ).first()
        
        if not assignment:
            return jsonify({'error': 'Assignment not found'}), 404
        
        if assignment.status != 'in_progress':
            return jsonify({'error': 'Assignment not in progress'}), 400
        
        data = request.get_json() or {}
        
        # Update assignment
        assignment.status = 'completed'
        assignment.completed_at = datetime.utcnow()
        assignment.notes = data.get('notes', '')
        
        # Calculate actual duration
        if assignment.started_at:
            duration = (assignment.completed_at - assignment.started_at).total_seconds() / 60
            assignment.actual_duration = int(duration)
        
        # Update room status
        room = assignment.room
        previous_status = room.status
        room.status = RoomStatus.VACANT_CLEAN
        room.last_cleaned = datetime.utcnow()
        
        # Record status change
        status_history = RoomStatusHistory(
            room_id=room.id,
            previous_status=previous_status,
            new_status=room.status,
            changed_by=user_id,
            reason='Cleaning completed'
        )
        
        db.session.add(status_history)
        db.session.commit()
        
        # Notify front office and supervisors
        NotificationService.notify_room_ready(room)
        
        # Emit real-time update
        socketio.emit('room_ready', {
            'room_id': room.id,
            'room_number': room.number,
            'assignment_id': assignment.id,
            'completed_by': user.first_name + ' ' + user.last_name
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Room cleaning completed',
            'assignment': assignment.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Complete cleaning error: {str(e)}")
        return jsonify({'error': 'Failed to complete cleaning'}), 500

@bp.route('/housekeeping/work-orders', methods=['POST'])
@jwt_required()
def create_maintenance_work_order():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_STAFF, UserRole.HOUSEKEEPING_SUPERVISOR]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['room_id', 'title', 'description']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        room = Room.query.get(data['room_id'])
        if not room:
            return jsonify({'error': 'Room not found'}), 404
        
        # Generate ticket number
        ticket_number = f"WO{datetime.now().strftime('%Y%m%d')}{WorkOrder.query.count() + 1:04d}"
        
        work_order = WorkOrder(
            ticket_number=ticket_number,
            type='maintenance',
            priority=data.get('priority', 'medium'),
            title=data['title'],
            description=data['description'],
            property_id=room.property_id,
            room_id=room.id,
            created_by=user_id,
            photos=data.get('photos', [])
        )
        
        db.session.add(work_order)
        db.session.commit()
        
        # Auto-assign to maintenance team
        WorkOrderService.auto_assign_maintenance_work_order(work_order)
        
        # Send notifications
        NotificationService.notify_maintenance_work_order_created(work_order)
        
        return jsonify({
            'message': 'Work order created successfully',
            'work_order': work_order.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Work order creation error: {str(e)}")
        return jsonify({'error': 'Failed to create work order'}), 500

@bp.route('/housekeeping/inventory/usage', methods=['POST'])
@jwt_required()
def record_inventory_usage():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.HOUSEKEEPING_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['room_id', 'items']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Here you would record inventory usage
        # For now, just return success
        
        return jsonify({'message': 'Inventory usage recorded'}), 200
        
    except Exception as e:
        current_app.logger.error(f"Inventory usage error: {str(e)}")
        return jsonify({'error': 'Failed to record inventory usage'}), 500

# =============================================================================
# app/api/supervisor.py
# =============================================================================

from flask import request, jsonify, current_app, render_template
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.user import User, UserRole, Staff
from app.models.room import Room, RoomAssignment, RoomStatus
from app.models.work_order import WorkOrder, WorkOrderStatus
from app.api import bp
from app.services.room_service import RoomService
from app.services.analytics_service import AnalyticsService
from datetime import datetime, date

@bp.route('/supervisor/dashboard', methods=['GET'])
@jwt_required()
def get_supervisor_dashboard():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Room status summary
        room_stats = db.session.query(
            Room.status,
            db.func.count(Room.id).label('count')
        ).filter_by(property_id=property_id).group_by(Room.status).all()
        
        room_summary = {status.value: 0 for status in RoomStatus}
        for stat in room_stats:
            room_summary[stat.status.value] = stat.count
        
        # Staff performance today
        staff_performance = db.session.query(
            Staff.id,
            User.first_name,
            User.last_name,
            db.func.count(RoomAssignment.id).label('rooms_assigned'),
            db.func.count(
                db.case([(RoomAssignment.status == 'completed', 1)])
            ).label('rooms_completed'),
            db.func.avg(RoomAssignment.actual_duration).label('avg_duration')
        ).join(User).join(RoomAssignment).filter(
            Staff.user_id.in_(
                db.session.query(User.id).filter_by(property_id=property_id)
            ),
            db.func.date(RoomAssignment.assigned_at) == today
        ).group_by(Staff.id, User.first_name, User.last_name).all()
        
        # Work orders summary
        work_order_stats = db.session.query(
            WorkOrder.status,
            db.func.count(WorkOrder.id).label('count')
        ).filter_by(property_id=property_id).filter(
            db.func.date(WorkOrder.created_at) == today
        ).group_by(WorkOrder.status).all()
        
        work_order_summary = {status.value: 0 for status in WorkOrderStatus}
        for stat in work_order_stats:
            work_order_summary[stat.status.value] = stat.count
        
        dashboard_data = {
            'room_summary': room_summary,
            'staff_performance': [
                {
                    'staff_id': perf.id,
                    'name': f"{perf.first_name} {perf.last_name}",
                    'rooms_assigned': perf.rooms_assigned,
                    'rooms_completed': perf.rooms_completed,
                    'completion_rate': round((perf.rooms_completed / perf.rooms_assigned * 100) if perf.rooms_assigned > 0 else 0, 1),
                    'avg_duration': round(float(perf.avg_duration), 1) if perf.avg_duration else 0
                }
                for perf in staff_performance
            ],
            'work_order_summary': work_order_summary,
            'date': today.isoformat()
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Supervisor dashboard error: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard data'}), 500

@bp.route('/supervisor/assign-rooms', methods=['POST'])
@jwt_required()
def assign_rooms():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        assignments = data.get('assignments', [])
        
        if not assignments:
            return jsonify({'error': 'No assignments provided'}), 400
        
        created_assignments = []
        
        for assignment_data in assignments:
            if not all(key in assignment_data for key in ['room_id', 'staff_id']):
                continue
            
            room = Room.query.get(assignment_data['room_id'])
            staff = Staff.query.get(assignment_data['staff_id'])
            
            if not room or not staff:
                continue
            
            # Check if room is already assigned today
            today = date.today()
            existing = RoomAssignment.query.filter(
                RoomAssignment.room_id == room.id,
                db.func.date(RoomAssignment.assigned_at) == today,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).first()
            
            if existing:
                continue
            
            assignment = RoomAssignment(
                room_id=room.id,
                staff_id=staff.id,
                estimated_duration=assignment_data.get('estimated_duration', 30),
                notes=assignment_data.get('notes', '')
            )
            
            db.session.add(assignment)
            created_assignments.append(assignment)
        
        db.session.commit()
        
        # Send notifications to staff
        for assignment in created_assignments:
            NotificationService.notify_room_assigned(assignment)
        
        return jsonify({
            'message': f'{len(created_assignments)} rooms assigned successfully',
            'assignments': [a.to_dict() for a in created_assignments]
        }), 201
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Room assignment error: {str(e)}")
        return jsonify({'error': 'Failed to assign rooms'}), 500

@bp.route('/supervisor/auto-assign', methods=['POST'])
@jwt_required()
def auto_assign_rooms():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        # Get rooms that need cleaning
        rooms_to_clean = Room.query.filter(
            Room.property_id == property_id,
            Room.status.in_([RoomStatus.VACANT_DIRTY, RoomStatus.OCCUPIED_DIRTY])
        ).all()
        
        # Get available staff
        available_staff = Staff.query.join(User).filter(
            User.property_id == property_id,
            User.role == UserRole.HOUSEKEEPING_STAFF,
            Staff.is_available == True
        ).all()
        
        if not available_staff:
            return jsonify({'error': 'No available staff'}), 400
        
        # Auto-assign using round-robin algorithm
        assignments = RoomService.auto_assign_rooms(rooms_to_clean, available_staff)
        
        return jsonify({
            'message': f'{len(assignments)} rooms auto-assigned',
            'assignments': [a.to_dict() for a in assignments]
        }), 201
        
    except Exception as e:
        current_app.logger.error(f"Auto-assign error: {str(e)}")
        return jsonify({'error': 'Failed to auto-assign rooms'}), 500

@bp.route('/supervisor/staff', methods=['GET'])
@jwt_required()
def get_staff_list():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        staff_list = db.session.query(Staff, User).join(User).filter(
            User.property_id == property_id,
            User.role.in_([UserRole.HOUSEKEEPING_STAFF, UserRole.MAINTENANCE_STAFF])
        ).all()
        
        staff_data = []
        for staff, user_obj in staff_list:
            staff_dict = staff.to_dict()
            staff_dict['user'] = user_obj.to_dict()
            
            # Get today's assignments
            today = date.today()
            assignments_count = RoomAssignment.query.filter(
                RoomAssignment.staff_id == staff.id,
                db.func.date(RoomAssignment.assigned_at) == today
            ).count()
            
            staff_dict['today_assignments'] = assignments_count
            staff_data.append(staff_dict)
        
        return jsonify({'staff': staff_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Staff list error: {str(e)}")
        return jsonify({'error': 'Failed to fetch staff list'}), 500

@bp.route('/supervisor/analytics', methods=['GET'])
@jwt_required()
def get_analytics():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        days = request.args.get('days', 7, type=int)
        
        analytics_data = AnalyticsService.get_property_analytics(property_id, days)
        
        return jsonify(analytics_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Analytics error: {str(e)}")
        return jsonify({'error': 'Failed to fetch analytics'}), 500

# =============================================================================
# app/api/front_office.py
# =============================================================================

from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestStatus
from app.models.room import Room, RoomStatus
from app.models.user import Guest
from app.api import bp
from app.services.notification_service import NotificationService
from datetime import datetime, date

@bp.route('/front-office/dashboard', methods=['GET'])
@jwt_required()
def get_front_office_dashboard():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.FRONT_OFFICE:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        today = date.today()
        
        # Room availability
        total_rooms = Room.query.filter_by(property_id=property_id).count()
        available_rooms = Room.query.filter(
            Room.property_id == property_id,
            Room.status == RoomStatus.VACANT_CLEAN
        ).count()
        
        # Guest requests today
        pending_requests = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.status.in_([RequestStatus.PENDING, RequestStatus.ACKNOWLEDGED]),
            db.func.date(GuestRequest.created_at) == today
        ).count()
        
        # Check-ins/check-outs today
        checkouts_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_out_date) == today
        ).count()
        
        checkins_today = Guest.query.join(Room).filter(
            Room.property_id == property_id,
            db.func.date(Guest.check_in_date) == today
        ).count()
        
        # Recent guest requests
        recent_requests = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at >= datetime.now().replace(hour=0, minute=0, second=0)
        ).order_by(GuestRequest.created_at.desc()).limit(10).all()
        
        requests_data = []
        for req in recent_requests:
            req_dict = req.to_dict()
            req_dict['guest'] = req.guest.to_dict()
            req_dict['room'] = req.room.to_dict()
            requests_data.append(req_dict)
        
        dashboard_data = {
            'occupancy': {
                'total_rooms': total_rooms,
                'available_rooms': available_rooms,
                'occupied_rooms': total_rooms - available_rooms,
                'occupancy_rate': round(((total_rooms - available_rooms) / total_rooms * 100) if total_rooms > 0 else 0, 1)
            },
            'requests': {
                'pending_requests': pending_requests,
                'recent_requests': requests_data
            },
            'guest_activity': {
                'checkouts_today': checkouts_today,
                'checkins_today': checkins_today
            },
            'date': today.isoformat()
        }
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        current_app.logger.error(f"Front office dashboard error: {str(e)}")
        return jsonify({'error': 'Failed to fetch dashboard data'}), 500

@bp.route('/front-office/rooms', methods=['GET'])
@jwt_required()
def get_room_status():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.FRONT_OFFICE:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        
        rooms = Room.query.filter_by(property_id=property_id).order_by(Room.floor, Room.number).all()
        
        rooms_data = []
        for room in rooms:
            room_dict = room.to_dict()
            
            # Add guest information if occupied
            if room.current_guest:
                guest_info = room.current_guest.to_dict()
                guest_info['user'] = room.current_guest.user.to_dict()
                room_dict['guest'] = guest_info
            
            # Add current assignment if any
            current_assignment = RoomAssignment.query.filter(
                RoomAssignment.room_id == room.id,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).first()
            
            if current_assignment:
                assignment_dict = current_assignment.to_dict()
                assignment_dict['staff'] = {
                    'name': f"{current_assignment.staff.user.first_name} {current_assignment.staff.user.last_name}",
                    'employee_id': current_assignment.staff.employee_id
                }
                room_dict['current_assignment'] = assignment_dict
            
            rooms_data.append(room_dict)
        
        return jsonify({'rooms': rooms_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Room status error: {str(e)}")
        return jsonify({'error': 'Failed to fetch room status'}), 500

@bp.route('/front-office/guest-requests', methods=['GET'])
@jwt_required()
def get_guest_requests():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.FRONT_OFFICE:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        status = request.args.get('status')
        
        query = GuestRequest.query.join(Room).filter(Room.property_id == property_id)
        
        if status:
            query = query.filter(GuestRequest.status == status)
        
        requests = query.order_by(GuestRequest.created_at.desc()).all()
        
        requests_data = []
        for req in requests:
            req_dict = req.to_dict()
            req_dict['guest'] = req.guest.to_dict()
            req_dict['guest']['user'] = req.guest.user.to_dict()
            req_dict['room'] = req.room.to_dict()
            
            if req.assignee:
                req_dict['assignee'] = {
                    'name': f"{req.assignee.first_name} {req.assignee.last_name}",
                    'role': req.assignee.role.value
                }
            
            requests_data.append(req_dict)
        
        return jsonify({'requests': requests_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Guest requests error: {str(e)}")
        return jsonify({'error': 'Failed to fetch guest requests'}), 500

@bp.route('/front-office/check-in', methods=['POST'])
@jwt_required()
def guest_check_in():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.FRONT_OFFICE:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        required_fields = ['guest_id', 'room_id']
        
        if not data or not all(field in data for field in required_fields):
            return jsonify({'error': 'Missing required fields'}), 400
        
        guest = Guest.query.get(data['guest_id'])
        room = Room.query.get(data['room_id'])
        
        if not guest or not room:
            return jsonify({'error': 'Guest or room not found'}), 404
        
        if room.status != RoomStatus.VACANT_CLEAN:
            return jsonify({'error': 'Room is not ready for check-in'}), 400
        
        # Update guest room assignment
        guest.room_id = room.id
        
        # Update room status
        room.status = RoomStatus.OCCUPIED_CLEAN
        
        db.session.commit()
        
        # Send welcome notification to guest
        NotificationService.notify_guest_checked_in(guest)
        
        # Emit real-time update
        socketio.emit('guest_checked_in', {
            'room_id': room.id,
            'guest_id': guest.id,
            'room_number': room.number
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Guest checked in successfully',
            'guest': guest.to_dict(),
            'room': room.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Check-in error: {str(e)}")
        return jsonify({'error': 'Failed to check in guest'}), 500

@bp.route('/front-office/check-out', methods=['POST'])
@jwt_required()
def guest_check_out():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.FRONT_OFFICE:
            return jsonify({'error': 'Access denied'}), 403
        
        data = request.get_json()
        
        if not data or 'guest_id' not in data:
            return jsonify({'error': 'Guest ID required'}), 400
        
        guest = Guest.query.get(data['guest_id'])
        
        if not guest or not guest.room_id:
            return jsonify({'error': 'Guest or room not found'}), 404
        
        room = guest.room
        
        # Update room status
        room.status = RoomStatus.VACANT_DIRTY
        
        # Clear guest room assignment
        guest.room_id = None
        
        db.session.commit()
        
        # Notify housekeeping about dirty room
        NotificationService.notify_room_needs_cleaning(room)
        
        # Emit real-time update
        socketio.emit('guest_checked_out', {
            'room_id': room.id,
            'room_number': room.number,
            'guest_id': guest.id
        }, room=f"property_{room.property_id}")
        
        return jsonify({
            'message': 'Guest checked out successfully',
            'room': room.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Check-out error: {str(e)}")
        return jsonify({'error': 'Failed to check out guest'}), 500

# =============================================================================
# app/api/maintenance.py
# =============================================================================

from flask import request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db, socketio
from app.models.user import User, UserRole
from app.models.work_order import WorkOrder, WorkOrderStatus, WorkOrderUpdate
from app.models.room import Room
from app.api import bp
from app.services.notification_service import NotificationService
from datetime import datetime, date

@bp.route('/maintenance/work-orders', methods=['GET'])
@jwt_required()
def get_maintenance_work_orders():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR]:
            return jsonify({'error': 'Access denied'}), 403
        
        property_id = user.property_id
        status = request.args.get('status')
        assigned_to_me = request.args.get('assigned_to_me', 'false').lower() == 'true'
        
        query = WorkOrder.query.filter_by(property_id=property_id, type='maintenance')
        
        if status:
            query = query.filter(WorkOrder.status == status)
        
        if assigned_to_me:
            query = query.filter(WorkOrder.assigned_to == user_id)
        
        work_orders = query.order_by(WorkOrder.priority.desc(), WorkOrder.created_at.desc()).all()
        
        work_orders_data = []
        for wo in work_orders:
            wo_dict = wo.to_dict()
            wo_dict['creator'] = wo.creator.to_dict()
            
            if wo.room:
                wo_dict['room'] = wo.room.to_dict()
            
            if wo.assignee:
                wo_dict['assignee'] = wo.assignee.to_dict()
            
            work_orders_data.append(wo_dict)
        
        return jsonify({'work_orders': work_orders_data}), 200
        
    except Exception as e:
        current_app.logger.error(f"Maintenance work orders error: {str(e)}")
        return jsonify({'error': 'Failed to fetch work orders'}), 500

@bp.route('/maintenance/work-orders/<int:work_order_id>/accept', methods=['POST'])
@jwt_required()
def accept_work_order():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.MAINTENANCE_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        work_order = WorkOrder.query.filter_by(
            id=work_order_id,
            assigned_to=user_id
        ).first()
        
        if not work_order:
            return jsonify({'error': 'Work order not found or not assigned to you'}), 404
        
        if work_order.status != WorkOrderStatus.ASSIGNED:
            return jsonify({'error': 'Work order cannot be accepted in current status'}), 400
        
        # Update work order status
        work_order.status = WorkOrderStatus.IN_PROGRESS
        work_order.started_at = datetime.utcnow()
        
        # Add update record
        update_record = WorkOrderUpdate(
            work_order_id=work_order.id,
            updated_by=user_id,
            update_type='status_change',
            previous_value='assigned',
            new_value='in_progress',
            comment='Work order accepted and started'
        )
        
        db.session.add(update_record)
        db.session.commit()
        
        # Notify supervisors
        NotificationService.notify_work_order_started(work_order)
        
        # Emit real-time update
        socketio.emit('work_order_updated', {
            'work_order_id': work_order.id,
            'status': work_order.status.value,
            'started_by': f"{user.first_name} {user.last_name}"
        }, room=f"property_{work_order.property_id}")
        
        return jsonify({
            'message': 'Work order accepted and started',
            'work_order': work_order.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Accept work order error: {str(e)}")
        return jsonify({'error': 'Failed to accept work order'}), 500

@bp.route('/maintenance/work-orders/<int:work_order_id>/complete', methods=['POST'])
@jwt_required()
def complete_work_order():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role != UserRole.MAINTENANCE_STAFF:
            return jsonify({'error': 'Access denied'}), 403
        
        work_order = WorkOrder.query.filter_by(
            id=work_order_id,
            assigned_to=user_id
        ).first()
        
        if not work_order:
            return jsonify({'error': 'Work order not found or not assigned to you'}), 404
        
        if work_order.status != WorkOrderStatus.IN_PROGRESS:
            return jsonify({'error': 'Work order is not in progress'}), 400
        
        data = request.get_json() or {}
        
        # Update work order
        work_order.status = WorkOrderStatus.COMPLETED
        work_order.completed_at = datetime.utcnow()
        work_order.resolution_notes = data.get('resolution_notes', '')
        work_order.materials_used = data.get('materials_used', [])
        work_order.cost = data.get('cost')
        
        # Calculate actual duration
        if work_order.started_at:
            duration = (work_order.completed_at - work_order.started_at).total_seconds() / 60
            work_order.actual_duration = int(duration)
        
        # Add update record
        update_record = WorkOrderUpdate(
            work_order_id=work_order.id,
            updated_by=user_id,
            update_type='completion',
            previous_value='in_progress',
            new_value='completed',
            comment=work_order.resolution_notes
        )
        
        db.session.add(update_record)
        db.session.commit()
        
        # Notify creator and supervisors
        NotificationService.notify_work_order_completed(work_order)
        
        # Emit real-time update
        socketio.emit('work_order_completed', {
            'work_order_id': work_order.id,
            'completed_by': f"{user.first_name} {user.last_name}",
            'room_id': work_order.room_id
        }, room=f"property_{work_order.property_id}")
        
        return jsonify({
            'message': 'Work order completed successfully',
            'work_order': work_order.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Complete work order error: {str(e)}")
        return jsonify({'error': 'Failed to complete work order'}), 500

@bp.route('/maintenance/work-orders/<int:work_order_id>/update', methods=['POST'])
@jwt_required()
def update_work_order():
    try:
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or user.role not in [UserRole.MAINTENANCE_STAFF, UserRole.MAINTENANCE_SUPERVISOR]:
            return jsonify({'error': 'Access denied'}), 403
        
        work_order = WorkOrder.query.get(work_order_id)
        
        if not work_order:
            return jsonify({'error': 'Work order not found'}), 404
        
        # Check permission
        if user.role == UserRole.MAINTENANCE_STAFF and work_order.assigned_to != user_id:
            return jsonify({'error': 'Not authorized to update this work order'}), 403
        
        data = request.get_json()
        
        if not data or 'comment' not in data:
            return jsonify({'error': 'Comment required'}), 400
        
        # Add update record
        update_record = WorkOrderUpdate(
            work_order_id=work_order.id,
            updated_by=user_id,
            update_type='comment',
            comment=data['comment']
        )
        
        # Update work order if status change
        if 'status' in data and user.role == UserRole.MAINTENANCE_SUPERVISOR:
            try:
                new_status = WorkOrderStatus(data['status'])
                update_record.previous_value = work_order.status.value
                update_record.new_value = new_status.value
                update_record.update_type = 'status_change'
                work_order.status = new_status
            except ValueError:
                return jsonify({'error': 'Invalid status'}), 400
        
        db.session.add(update_record)
        db.session.commit()
        
        return jsonify({
            'message': 'Work order updated successfully',
            'update': {
                'id': update_record.id,
                'comment': update_record.comment,
                'updated_by': f"{user.first_name} {user.last_name}",
                'created_at': update_record.created_at.isoformat()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        current_app.logger.error(f"Update work order error: {str(e)}")
        return jsonify({'error': 'Failed to update work order'}), 500

# =============================================================================
# app/services/auth_service.py
# =============================================================================

from app.models.user import User, UserRole
from app import db
from flask_jwt_extended import create_access_token, create_refresh_token
from datetime import datetime

class AuthService:
    @staticmethod
    def authenticate_user(email, password):
        """Authenticate user and return tokens"""
        user = User.query.filter_by(email=email.lower(), is_active=True).first()
        
        if not user or not user.check_password(password):
            return None
        
        # Update last login
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        access_token = create_access_token(identity=user.id)
        refresh_token = create_refresh_token(identity=user.id)
        
        return {
            'access_token': access_token,
            'refresh_token': refresh_token,
            'user': user.to_dict()
        }
    
    @staticmethod
    def create_guest_user(booking_data):
        """Create a temporary guest user for app access"""
        user = User(
            email=booking_data['email'],
            first_name=booking_data['first_name'],
            last_name=booking_data['last_name'],
            phone=booking_data.get('phone'),
            role=UserRole.GUEST,
            property_id=booking_data['property_id']
        )
        user.set_password(booking_data['temp_password'])
        
        db.session.add(user)
        db.session.flush()  # Get user ID
        
        from app.models.user import Guest
        guest = Guest(
            user_id=user.id,
            booking_reference=booking_data['booking_reference'],
            check_in_date=booking_data['check_in_date'],
            check_out_date=booking_data['check_out_date'],
            room_id=booking_data.get('room_id'),
            preferences=booking_data.get('preferences', {}),
            special_requests=booking_data.get('special_requests')
        )
        
        db.session.add(guest)
        db.session.commit()
        
        return user

# =============================================================================
# app/services/notification_service.py
# =============================================================================

from app import db, socketio, mail
from app.models.notification import Notification, NotificationType, NotificationPriority
from app.models.user import User, UserRole
from flask_mail import Message
from flask import current_app
import json

class NotificationService:
    @staticmethod
    def create_notification(user_id, notification_type, title, message, data=None, priority=NotificationPriority.MEDIUM):
        """Create a new notification"""
        notification = Notification(
            user_id=user_id,
            type=notification_type,
            priority=priority,
            title=title,
            message=message,
            data=data or {}
        )
        
        db.session.add(notification)
        db.session.commit()
        
        # Send real-time notification
        socketio.emit('notification', notification.to_dict(), room=f"user_{user_id}")
        
        return notification
    
    @staticmethod
    def notify_guest_request_created(guest_request):
        """Notify staff about new guest request"""
        # Notify front office
        front_office_users = User.query.filter_by(
            role=UserRole.FRONT_OFFICE,
            property_id=guest_request.room.property_id,
            is_active=True
        ).all()
        
        for user in front_office_users:
            NotificationService.create_notification(
                user_id=user.id,
                notification_type=NotificationType.GUEST_REQUEST,
                title="New Guest Request",
                message=f"Room {guest_request.room.number}: {guest_request.title}",
                data={
                    'request_id': guest_request.id,
                    'room_number': guest_request.room.number,
                    'type': guest_request.type.value
                },
                priority=NotificationPriority.HIGH
            )
    
    @staticmethod
    def notify_room_assigned(assignment):
        """Notify staff about room assignment"""
        NotificationService.create_notification(
            user_id=assignment.staff.user_id,
            notification_type=NotificationType.WORK_ORDER_ASSIGNED,
            title="New Room Assignment",
            message=f"Room {assignment.room.number} assigned for cleaning",
            data={
                'assignment_id': assignment.id,
                'room_id': assignment.room.id,
                'room_number': assignment.room.number
            },
            priority=NotificationPriority.MEDIUM
        )
    
    @staticmethod
    def notify_room_ready(room):
        """Notify front office that room is ready"""
        front_office_users = User.query.filter_by(
            role=UserRole.FRONT_OFFICE,
            property_id=room.property_id,
            is_active=True
        ).all()
        
        for user in front_office_users:
            NotificationService.create_notification(
                user_id=user.id,
                notification_type=NotificationType.ROOM_READY,
                title="Room Ready",
                message=f"Room {room.number} is clean and ready for guests",
                data={
                    'room_id': room.id,
                    'room_number': room.number
                },
                priority=NotificationPriority.HIGH
            )
    
    @staticmethod
    def notify_maintenance_work_order_created(work_order):
        """Notify maintenance team about new work order"""
        maintenance_users = User.query.filter_by(
            role=UserRole.MAINTENANCE_STAFF,
            property_id=work_order.property_id,
            is_active=True
        ).all()
        
        for user in maintenance_users:
            NotificationService.create_notification(
                user_id=user.id,
                notification_type=NotificationType.WORK_ORDER_ASSIGNED,
                title="New Maintenance Request",
                message=f"Room {work_order.room.number if work_order.room else 'N/A'}: {work_order.title}",
                data={
                    'work_order_id': work_order.id,
                    'room_id': work_order.room_id,
                    'priority': work_order.priority.value
                },
                priority=NotificationPriority.HIGH if work_order.priority.value == 'urgent' else NotificationPriority.MEDIUM
            )

    @staticmethod
    def notify_work_order_completed(work_order):
        """Notify creator that work order is completed"""
        NotificationService.create_notification(
            user_id=work_order.created_by,
            notification_type=NotificationType.WORK_ORDER_COMPLETED,
            title="Work Order Completed",
            message=f"Work order #{work_order.ticket_number} has been completed",
            data={
                'work_order_id': work_order.id,
                'ticket_number': work_order.ticket_number
            },
            priority=NotificationPriority.MEDIUM
        )

# =============================================================================
# app/services/work_order_service.py
# =============================================================================

from app import db
from app.models.work_order import WorkOrder, WorkOrderType, WorkOrderPriority
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestType
from datetime import datetime, timedelta

class WorkOrderService:
    @staticmethod
    def auto_assign_guest_request(guest_request):
        """Auto-assign guest request to appropriate department"""
        department_mapping = {
            RequestType.ROOM_SERVICE: UserRole.FRONT_OFFICE,
            RequestType.HOUSEKEEPING: UserRole.HOUSEKEEPING_STAFF,
            RequestType.MAINTENANCE: UserRole.MAINTENANCE_STAFF,
            RequestType.CONCIERGE: UserRole.FRONT_OFFICE,
            RequestType.RESTAURANT: UserRole.FRONT_OFFICE,
            RequestType.SPA: UserRole.FRONT_OFFICE,
            RequestType.TRANSPORT: UserRole.FRONT_OFFICE
        }
        
        target_role = department_mapping.get(guest_request.type, UserRole.FRONT_OFFICE)
        
        # Find available staff member
        available_staff = User.query.filter_by(
            role=target_role,
            property_id=guest_request.room.property_id,
            is_active=True
        ).first()
        
        if available_staff:
            guest_request.assigned_to = available_staff.id
            guest_request.department = target_role.value
            guest_request.acknowledged_at = datetime.utcnow()
            db.session.commit()
        
        return guest_request
    
    @staticmethod
    def auto_assign_maintenance_work_order(work_order):
        """Auto-assign maintenance work order to available technician"""
        # Find available maintenance staff
        available_staff = User.query.filter_by(
            role=UserRole.MAINTENANCE_STAFF,
            property_id=work_order.property_id,
            is_active=True
        ).join(User.staff_profile).filter_by(is_available=True).first()
        
        if available_staff:
            work_order.assigned_to = available_staff.id
            work_order.assigned_at = datetime.utcnow()
            work_order.status = 'assigned'
            
            # Set due date based on priority
            priority_hours = {
                'low': 72,
                'medium': 24,
                'high': 8,
                'urgent': 4,
                'emergency': 1
            }
            
            hours = priority_hours.get(work_order.priority.value, 24)
            work_order.due_date = datetime.utcnow() + timedelta(hours=hours)
            
            db.session.commit()
        
        return work_order
    
    @staticmethod
    def escalate_overdue_work_orders():
        """Escalate overdue work orders"""
        overdue_orders = WorkOrder.query.filter(
            WorkOrder.due_date < datetime.utcnow(),
            WorkOrder.status.in_(['open', 'assigned', 'in_progress'])
        ).all()
        
        for order in overdue_orders:
            # Escalate to supervisor
            supervisor = User.query.filter_by(
                role=UserRole.MAINTENANCE_SUPERVISOR,
                property_id=order.property_id,
                is_active=True
            ).first()
            
            if supervisor:
                NotificationService.create_notification(
                    user_id=supervisor.id,
                    notification_type=NotificationType.EMERGENCY,
                    title="Overdue Work Order",
                    message=f"Work Order #{order.ticket_number} is overdue",
                    data={'work_order_id': order.id},
                    priority=NotificationPriority.URGENT
                )

# =============================================================================
# app/services/room_service.py
# =============================================================================

from app import db
from app.models.room import Room, RoomAssignment, RoomStatus
from app.models.user import Staff
from datetime import datetime, date
import random

class RoomService:
    @staticmethod
    def auto_assign_rooms(rooms, staff_list):
        """Auto-assign rooms to available staff using round-robin"""
        if not rooms or not staff_list:
            return []
        
        assignments = []
        staff_index = 0
        
        for room in rooms:
            # Check if room is already assigned today
            today = date.today()
            existing = RoomAssignment.query.filter(
                RoomAssignment.room_id == room.id,
                db.func.date(RoomAssignment.assigned_at) == today,
                RoomAssignment.status.in_(['assigned', 'in_progress'])
            ).first()
            
            if existing:
                continue
            
            # Assign to next available staff member
            staff = staff_list[staff_index % len(staff_list)]
            
            # Estimate duration based on room type and status
            duration_map = {
                'standard': 30,
                'deluxe': 45,
                'suite': 60,
                'presidential': 90
            }
            
            base_duration = duration_map.get(room.room_type.value, 30)
            if room.status == RoomStatus.OCCUPIED_DIRTY:
                base_duration += 15  # Extra time for checkout cleaning
            
            assignment = RoomAssignment(
                room_id=room.id,
                staff_id=staff.id,
                estimated_duration=base_duration,
                notes=f"Auto-assigned on {datetime.now().strftime('%Y-%m-%d %H:%M')}"
            )
            
            db.session.add(assignment)
            assignments.append(assignment)
            
            staff_index += 1
        
        db.session.commit()
        return assignments
    
    @staticmethod
    def get_room_cleaning_priority(room):
        """Calculate room cleaning priority score"""
        priority_score = 0
        
        # Base priority by status
        status_priority = {
            RoomStatus.VACANT_DIRTY: 10,
            RoomStatus.OCCUPIED_DIRTY: 8,
            RoomStatus.MAINTENANCE_REQUIRED: 6
        }
        
        priority_score += status_priority.get(room.status, 0)
        
        # Check if guest checking in today
        if hasattr(room, 'upcoming_checkin'):
            priority_score += 20
        
        # VIP room bonus
        if room.room_type.value in ['suite', 'presidential']:
            priority_score += 5
        
        return priority_score
    
    @staticmethod
    def optimize_staff_schedule(property_id, date_obj):
        """Optimize staff schedule for given date"""
        # Get all rooms that need cleaning
        rooms = Room.query.filter_by(property_id=property_id).filter(
            Room.status.in_([RoomStatus.VACANT_DIRTY, RoomStatus.OCCUPIED_DIRTY])
        ).all()
        
        # Get available staff
        available_staff = Staff.query.join(User).filter(
            User.property_id == property_id,
            User.role == UserRole.HOUSEKEEPING_STAFF,
            Staff.is_available == True
        ).all()
        
        # Sort rooms by priority
        rooms.sort(key=lambda r: RoomService.get_room_cleaning_priority(r), reverse=True)
        
        # Assign rooms to staff
        return RoomService.auto_assign_rooms(rooms, available_staff)

# =============================================================================
# app/services/analytics_service.py
# =============================================================================

from app import db
from app.models.room import RoomAssignment, Room
from app.models.work_order import WorkOrder
from app.models.guest_request import GuestRequest
from app.models.user import User, Staff
from datetime import datetime, timedelta, date
from sqlalchemy import func

class AnalyticsService:
    @staticmethod
    def get_property_analytics(property_id, days=7):
        """Get comprehensive analytics for a property"""
        end_date = date.today()
        start_date = end_date - timedelta(days=days)
        
        analytics = {
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'days': days
            },
            'housekeeping_performance': AnalyticsService.get_housekeeping_analytics(property_id, start_date, end_date),
            'guest_satisfaction': AnalyticsService.get_guest_satisfaction_analytics(property_id, start_date, end_date),
            'maintenance_metrics': AnalyticsService.get_maintenance_analytics(property_id, start_date, end_date),
            'operational_efficiency': AnalyticsService.get_operational_efficiency(property_id, start_date, end_date)
        }
        
        return analytics
    
    @staticmethod
    def get_housekeeping_analytics(property_id, start_date, end_date):
        """Get housekeeping performance analytics"""
        # Rooms cleaned per day
        daily_cleaning = db.session.query(
            func.date(RoomAssignment.completed_at).label('date'),
            func.count(RoomAssignment.id).label('rooms_cleaned'),
            func.avg(RoomAssignment.actual_duration).label('avg_duration')
        ).join(Room).filter(
            Room.property_id == property_id,
            RoomAssignment.completed_at.between(start_date, end_date),
            RoomAssignment.status == 'completed'
        ).group_by(func.date(RoomAssignment.completed_at)).all()
        
        # Staff productivity
        staff_productivity = db.session.query(
            Staff.id,
            User.first_name,
            User.last_name,
            func.count(RoomAssignment.id).label('rooms_completed'),
            func.avg(RoomAssignment.actual_duration).label('avg_duration'),
            func.sum(RoomAssignment.actual_duration).label('total_time')
        ).join(User).join(RoomAssignment).join(Room).filter(
            Room.property_id == property_id,
            RoomAssignment.completed_at.between(start_date, end_date),
            RoomAssignment.status == 'completed'
        ).group_by(Staff.id, User.first_name, User.last_name).all()
        
        return {
            'daily_cleaning': [
                {
                    'date': clean.date.isoformat(),
                    'rooms_cleaned': clean.rooms_cleaned,
                    'avg_duration': round(float(clean.avg_duration), 1) if clean.avg_duration else 0
                }
                for clean in daily_cleaning
            ],
            'staff_productivity': [
                {
                    'staff_id': prod.id,
                    'name': f"{prod.first_name} {prod.last_name}",
                    'rooms_completed': prod.rooms_completed,
                    'avg_duration': round(float(prod.avg_duration), 1) if prod.avg_duration else 0,
                    'total_hours': round(float(prod.total_time) / 60, 1) if prod.total_time else 0
                }
                for prod in staff_productivity
            ]
        }
    
    @staticmethod
    def get_guest_satisfaction_analytics(property_id, start_date, end_date):
        """Get guest satisfaction metrics"""
        # Average rating by service type
        service_ratings = db.session.query(
            GuestRequest.type,
            func.avg(GuestRequest.guest_rating).label('avg_rating'),
            func.count(GuestRequest.id).label('total_requests'),
            func.count(GuestRequest.guest_rating).label('rated_requests')
        ).join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at.between(start_date, end_date)
        ).group_by(GuestRequest.type).all()
        
        # Response time analysis
        response_times = db.session.query(
            GuestRequest.type,
            func.avg(
                func.extract('epoch', GuestRequest.completed_at - GuestRequest.created_at) / 60
            ).label('avg_response_time')
        ).join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at.between(start_date, end_date),
            GuestRequest.completed_at.isnot(None)
        ).group_by(GuestRequest.type).all()
        
        return {
            'service_ratings': [
                {
                    'service_type': rating.type.value,
                    'avg_rating': round(float(rating.avg_rating), 2) if rating.avg_rating else 0,
                    'total_requests': rating.total_requests,
                    'response_rate': round((rating.rated_requests / rating.total_requests * 100), 1) if rating.total_requests > 0 else 0
                }
                for rating in service_ratings
            ],
            'response_times': [
                {
                    'service_type': resp.type.value,
                    'avg_response_time_minutes': round(float(resp.avg_response_time), 1) if resp.avg_response_time else 0
                }
                for resp in response_times
            ]
        }
    
    @staticmethod
    def get_maintenance_analytics(property_id, start_date, end_date):
        """Get maintenance performance metrics"""
        # Work order completion stats
        maintenance_stats = db.session.query(
            WorkOrder.priority,
            func.count(WorkOrder.id).label('total_orders'),
            func.count(
                func.case([(WorkOrder.status == 'completed', 1)])
            ).label('completed_orders'),
            func.avg(
                func.extract('epoch', WorkOrder.completed_at - WorkOrder.created_at) / 3600
            ).label('avg_completion_time_hours')
        ).filter(
            WorkOrder.property_id == property_id,
            WorkOrder.created_at.between(start_date, end_date),
            WorkOrder.type == 'maintenance'
        ).group_by(WorkOrder.priority).all()
        
        return {
            'priority_stats': [
                {
                    'priority': stat.priority.value,
                    'total_orders': stat.total_orders,
                    'completed_orders': stat.completed_orders,
                    'completion_rate': round((stat.completed_orders / stat.total_orders * 100), 1) if stat.total_orders > 0 else 0,
                    'avg_completion_hours': round(float(stat.avg_completion_time_hours), 1) if stat.avg_completion_time_hours else 0
                }
                for stat in maintenance_stats
            ]
        }
    
    @staticmethod
    def get_operational_efficiency(property_id, start_date, end_date):
        """Calculate operational efficiency metrics"""
        # Room turnover time
        total_rooms = Room.query.filter_by(property_id=property_id).count()
        
        # Average time from checkout to ready
        turnover_times = db.session.query(
            func.avg(
                func.extract('epoch', RoomAssignment.completed_at - RoomAssignment.assigned_at) / 60
            ).label('avg_turnover_minutes')
        ).join(Room).filter(
            Room.property_id == property_id,
            RoomAssignment.completed_at.between(start_date, end_date),
            RoomAssignment.status == 'completed'
        ).scalar()
        
        # Service request volume
        request_volume = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at.between(start_date, end_date)
        ).count()
        
        return {
            'total_rooms': total_rooms,
            'avg_turnover_minutes': round(float(turnover_times), 1) if turnover_times else 0,
            'daily_request_volume': round(request_volume / 7, 1),  # Average per day
            'efficiency_score': AnalyticsService.calculate_efficiency_score(property_id, start_date, end_date)
        }
    
    @staticmethod
    def calculate_efficiency_score(property_id, start_date, end_date):
        """Calculate overall efficiency score (0-100)"""
        # This is a simplified efficiency calculation
        # In practice, you'd want more sophisticated metrics
        
        # Factors: completion rate, response time, guest satisfaction
        
        # Room completion rate
        total_assignments = RoomAssignment.query.join(Room).filter(
            Room.property_id == property_id,
            RoomAssignment.assigned_at.between(start_date, end_date)
        ).count()
        
        completed_assignments = RoomAssignment.query.join(Room).filter(
            Room.property_id == property_id,
            RoomAssignment.assigned_at.between(start_date, end_date),
            RoomAssignment.status == 'completed'
        ).count()
        
        completion_rate = (completed_assignments / total_assignments) if total_assignments > 0 else 0
        
        # Guest satisfaction
        avg_rating = db.session.query(
            func.avg(GuestRequest.guest_rating)
        ).join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at.between(start_date, end_date),
            GuestRequest.guest_rating.isnot(None)
        ).scalar()
        
        satisfaction_score = (float(avg_rating) / 5) if avg_rating else 0.7  # Default to 70%
        
        # Combine scores
        efficiency_score = (completion_rate * 0.5 + satisfaction_score * 0.5) * 100
        
        return round(efficiency_score, 1)

# =============================================================================
# app/utils/decorators.py
# =============================================================================

from functools import wraps
from flask import jsonify
from flask_jwt_extended import get_jwt_identity
from app.models.user import User, UserRole

def role_required(*allowed_roles):
    """Decorator to check if user has required role"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = get_jwt_identity()
            user = User.query.get(user_id)
            
            if not user or user.role not in allowed_roles:
                return jsonify({'error': 'Insufficient permissions'}), 403
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def property_access_required(f):
    """Decorator to ensure user has access to the property"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = get_jwt_identity()
        user = User.query.get(user_id)
        
        if not user or not user.property_id:
            return jsonify({'error': 'No property access'}), 403
        
        return f(*args, **kwargs)
    return decorated_function

# =============================================================================
# app/utils/validators.py
# =============================================================================

import re
from email_validator import validate_email as email_validate, EmailNotValidError

def validate_email(email):
    """Validate email format"""
    try:
        email_validate(email)
        return True
    except EmailNotValidError:
        return False

def validate_password(password):
    """Validate password strength"""
    if len(password) < 8:
        return False
    
    # Check for at least one digit, one letter
    if not re.search(r'[A-Za-z]', password) or not re.search(r'\d', password):
        return False
    
    return True

def validate_phone(phone):
    """Validate phone number format"""
    phone_pattern = r'^\+?[\d\s\-\(\)]{10,}
                
    return bool(re.match(phone_pattern, phone))

# =============================================================================
# app/utils/helpers.py
# =============================================================================

import os
import uuid
from PIL import Image
from flask import current_app
import boto3
from botocore.exceptions import ClientError

def save_uploaded_file(file, folder='general'):
    """Save uploaded file and return file path"""
    if not file:
        return None
    
    # Generate unique filename
    filename = str(uuid.uuid4()) + '.' + file.filename.rsplit('.', 1)[1].lower()
    
    # Create upload directory if it doesn't exist
    upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
    os.makedirs(upload_dir, exist_ok=True)
    
    file_path = os.path.join(upload_dir, filename)
    file.save(file_path)
    
    # Resize image if it's an image file
    if file.filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        resize_image(file_path)
    
    return file_path

def resize_image(file_path, max_size=(1024, 1024)):
    """Resize image to maximum dimensions"""
    try:
        with Image.open(file_path) as img:
            img.thumbnail(max_size, Image.Resampling.LANCZOS)
            img.save(file_path, optimize=True, quality=85)
    except Exception as e:
        current_app.logger.error(f"Image resize error: {str(e)}")

def upload_to_s3(file_path, bucket_name, object_name=None):
    """Upload file to AWS S3"""
    if object_name is None:
        object_name = os.path.basename(file_path)
    
    s3_client = boto3.client(
        's3',
        aws_access_key_id=current_app.config['AWS_ACCESS_KEY_ID'],
        aws_secret_access_key=current_app.config['AWS_SECRET_ACCESS_KEY']
    )
    
    try:
        s3_client.upload_file(file_path, bucket_name, object_name)
        return f"https://{bucket_name}.s3.amazonaws.com/{object_name}"
    except ClientError as e:
        current_app.logger.error(f"S3 upload error: {str(e)}")
        return None

# =============================================================================
# app/web/__init__.py (Web Routes for HTML Interface)
# =============================================================================

from flask import Blueprint

bp = Blueprint('web', __name__)

from app.web import supervisor, front_office, maintenance

# =============================================================================
# app/web/supervisor.py
# =============================================================================

from flask import render_template, request, redirect, url_for, flash
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.web import bp
from app.models.user import User, UserRole

@bp.route('/supervisor/dashboard')
@jwt_required()
def supervisor_dashboard():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
        flash('Access denied', 'error')
        return redirect(url_for('web.login'))
    
    return render_template('supervisor/dashboard.html', user=user)

@bp.route('/supervisor/staff-management')
@jwt_required()
def staff_management():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
        flash('Access denied', 'error')
        return redirect(url_for('web.login'))
    
    return render_template('supervisor/staff_management.html', user=user)

@bp.route('/supervisor/room-assignments')
@jwt_required()
def room_assignments():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
        flash('Access denied', 'error')
        return redirect(url_for('web.login'))
    
    return render_template('supervisor/room_assignments.html', user=user)

@bp.route('/supervisor/analytics')
@jwt_required()
def analytics_dashboard():
    user_id = get_jwt_identity()
    user = User.query.get(user_id)
    
    if not user or user.role not in [UserRole.HOUSEKEEPING_SUPERVISOR, UserRole.MANAGER]:
        flash('Access denied', 'error')
        return redirect(url_for('web.login'))
    
    return render_template('supervisor/analytics.html', user=user)

# =============================================================================
# run.py (Application Entry Point)
# =============================================================================

import os
from app import create_app, db, socketio
from app.models import *  # Import all models

app = create_app()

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
        'Notification': Notification
    }

if __name__ == '__main__':
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)

# =============================================================================
# HTML Templates Structure
# =============================================================================

"""
Required HTML Templates to be created:

templates/
├── base.html                    # Base template with common layout
├── auth/
│   ├── login.html              # Login page for all users
│   └── register.html           # Registration page
├── supervisor/
│   ├── dashboard.html          # Main supervisor dashboard
│   ├── staff_management.html   # Staff management interface
│   ├── room_assignments.html   # Room assignment interface
│   ├── analytics.html          # Analytics and reports
│   └── work_orders.html        # Work order management
├── front_office/
│   ├── dashboard.html          # Front office dashboard
│   ├── guest_requests.html     # Guest requests management
│   ├── room_status.html        # Room status overview
│   ├── check_in.html           # Guest check-in interface
│   └── check_out.html          # Guest check-out interface
├── maintenance/
│   ├── dashboard.html          # Maintenance dashboard
│   ├── work_orders.html        # Work orders list and management
│   ├── work_order_detail.html  # Individual work order details
│   └── inventory.html          # Maintenance inventory
└── components/
    ├── sidebar.html            # Common sidebar navigation
    ├── header.html             # Common header
    ├── notifications.html      # Notification component
    └── modals.html             # Common modal templates

Key Features for Each HTML Interface:

1. Supervisor Dashboard (supervisor/dashboard.html):
   - Real-time room status grid
   - Staff performance metrics
   - Work order summary
   - Drag-and-drop room assignments
   - Live notifications
   - Analytics charts

2. Front Office Dashboard (front_office/dashboard.html):
   - Room availability matrix
   - Guest requests queue
   - Check-in/check-out timeline
   - Real-time room status updates
   - Guest communication interface

3. Maintenance Dashboard (maintenance/dashboard.html):
   - Work order priority queue
   - Equipment status tracking
   - Parts inventory levels
   - Technician schedules
   - Photo upload for issues

4. Base Template Features:
   - Responsive design (Bootstrap 5)
   - Real-time WebSocket integration
   - Progressive Web App (PWA) capabilities
   - Dark/light theme toggle
   - Multi-language support
   - Print-friendly layouts

JavaScript Libraries Required:
- Socket.io client (real-time updates)
- Chart.js (analytics charts)
- DataTables (sortable lists)
- Bootstrap 5 (UI framework)
- jQuery (DOM manipulation)
- Moment.js (date/time formatting)
- SweetAlert2 (beautiful alerts)
- Dropzone.js (file uploads)

CSS Framework:
- Bootstrap 5 with custom theme
- Font Awesome icons
- Custom CSS for hotel-specific styling
- Responsive grid system
- Animation libraries (AOS, Animate.css)

Each template should include:
- CSRF protection
- Form validation
- Loading states
- Error handling
- Success/failure notifications
- Help tooltips
- Keyboard shortcuts
- Accessibility features
"""

# =============================================================================
# Database Migration Commands
# =============================================================================

"""
To set up the database:

1. Initialize migration repository:
   flask db init

2. Create first migration:
   flask db migrate -m "Initial migration"

3. Apply migration:
   flask db upgrade

4. Create sample data:
   python create_sample_data.py
"""

# =============================================================================
# Deployment Configuration
# =============================================================================

"""
Production deployment with Gunicorn:

gunicorn_config.py:
bind = "0.0.0.0:5000"
workers = 4
worker_class = "eventlet"
worker_connections = 1000
max_requests = 1000
max_requests_jitter = 100
timeout = 30
keepalive = 2

Docker deployment:
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["gunicorn", "--config", "gunicorn_config.py", "run:app"]

Environment Variables for Production:
- DATABASE_URL
- REDIS_URL
- SECRET_KEY
- JWT_SECRET_KEY
- AWS_ACCESS_KEY_ID
- AWS_SECRET_ACCESS_KEY
- MAIL_SERVER credentials
- TWILIO credentials
"""

Admin: admin@hotelops.com / admin123
Manager: manager@grandluxe.com / manager123
Front Office: frontdesk1@grandluxe.com / front123
Housekeeping: alice.cleaning@grandluxe.com / staff123
Maintenance: john.maintenance@grandluxe.com / maint123
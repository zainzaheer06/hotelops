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
    is_available = db.Column(db.Boolean, default=True)  # For staff availability toggle
    last_login = db.Column(db.DateTime)
    last_active_at = db.Column(db.DateTime)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships - no backref conflicts
    user_property = db.relationship('Property', back_populates='property_users')
    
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
    hourly_rate = db.Column(db.Numeric(10, 2))
    is_available = db.Column(db.Boolean, default=True)
    
    # Relationship
    user = db.relationship('User', backref='staff_profile')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'employee_id': self.employee_id,
            'department': self.department,
            'shift_start': self.shift_start.isoformat() if self.shift_start else None,
            'shift_end': self.shift_end.isoformat() if self.shift_end else None,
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
    user = db.relationship('User', backref='guest_profile')
    room = db.relationship('Room', backref='current_guest')
    
    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'booking_reference': self.booking_reference,
            'check_in_date': self.check_in_date.isoformat(),
            'check_out_date': self.check_out_date.isoformat(),
            'room_id': self.room_id,
            'room': {'number': self.room.number, 'id': self.room.id} if self.room else None,
            'preferences': self.preferences,
            'special_requests': self.special_requests
        }
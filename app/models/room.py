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
    
    # Relationships - avoid backref conflicts
    room_property = db.relationship('Property', back_populates='property_rooms')
    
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
    room = db.relationship('Room', backref='assignments')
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
    room = db.relationship('Room', backref='status_history')
    changed_by_user = db.relationship('User', backref='room_status_changes')
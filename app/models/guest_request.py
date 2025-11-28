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
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    department = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    acknowledged_at = db.Column(db.DateTime)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    requested_for = db.Column(db.DateTime)
    guest_rating = db.Column(db.Integer)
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
            'room_number': self.room.number if self.room else None,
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
            'staff_notes': self.staff_notes,
            'room': {
                'id': self.room.id,
                'number': self.room.number
            } if self.room else None,
            'guest': {
                'id': self.guest.id,
                'name': f"{self.guest.user.first_name} {self.guest.user.last_name}" if self.guest and self.guest.user else None
            } if self.guest else None
        }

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
    property_id = db.Column(db.Integer, db.ForeignKey('properties.id'), nullable=False)
    room_id = db.Column(db.Integer, db.ForeignKey('rooms.id'), nullable=True)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    assigned_to = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    assigned_at = db.Column(db.DateTime)
    started_at = db.Column(db.DateTime)
    completed_at = db.Column(db.DateTime)
    due_date = db.Column(db.DateTime)
    estimated_duration = db.Column(db.Integer)
    actual_duration = db.Column(db.Integer)
    cost = db.Column(db.Numeric(10, 2))
    materials_used = db.Column(db.JSON)
    photos = db.Column(db.JSON)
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
    update_type = db.Column(db.String(50), nullable=False)
    previous_value = db.Column(db.String(200))
    new_value = db.Column(db.String(200))
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # Relationships
    updater = db.relationship('User', backref='work_order_updates')

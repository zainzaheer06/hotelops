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
    property_rooms = db.relationship('Room', back_populates='room_property')
    property_users = db.relationship('User', back_populates='user_property')
    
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
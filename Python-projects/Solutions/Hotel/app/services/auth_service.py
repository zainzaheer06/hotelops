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
        db.session.flush()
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

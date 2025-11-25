from app import db
from app.models.room import RoomAssignment, Room
from app.models.work_order import WorkOrder
from app.models.guest_request import GuestRequest
from app.models.user import User, Staff
from datetime import datetime, date, time, timedelta  # Add timedelta here
from sqlalchemy import func

class AnalyticsService:
    @staticmethod
    def get_property_analytics(property_id, days=7):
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
        return Analytics


    @staticmethod
    def get_housekeeping_analytics(property_id, start_date, end_date):
        daily_cleaning = db.session.query(
            func.date(RoomAssignment.completed_at).label('date'),
            func.count(RoomAssignment.id).label('rooms_cleaned'),
            func.avg(RoomAssignment.actual_duration).label('avg_duration')
        ).join(Room).filter(
            Room.property_id == property_id,
            RoomAssignment.completed_at.between(start_date, end_date),
            RoomAssignment.status == 'completed'
        ).group_by(func.date(RoomAssignment.completed_at)).all()
        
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
                    'date': str(clean.date),  # Convert to string instead of calling isoformat()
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
        service_ratings = db.session.query(
            GuestRequest.type,
            func.avg(GuestRequest.guest_rating).label('avg_rating'),
            func.count(GuestRequest.id).label('total_requests'),
            func.count(GuestRequest.guest_rating).label('rated_requests')
        ).join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at.between(start_date, end_date)
        ).group_by(GuestRequest.type).all()
        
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
                    'service_type': str(rating.type),  # Convert enum to string
                    'avg_rating': round(float(rating.avg_rating), 2) if rating.avg_rating else 0,
                    'total_requests': rating.total_requests,
                    'response_rate': round((rating.rated_requests / rating.total_requests * 100), 1) if rating.total_requests > 0 else 0
                }
                for rating in service_ratings
            ],
            'response_times': [
                {
                    'service_type': str(resp.type),  # Convert enum to string
                    'avg_response_time_minutes': round(float(resp.avg_response_time), 1) if resp.avg_response_time else 0
                }
                for resp in response_times
            ]
        }   
    @staticmethod
    def get_maintenance_analytics(property_id, start_date, end_date):
        maintenance_stats = db.session.query(
            WorkOrder.priority,
            func.count(WorkOrder.id).label('total_orders'),
            func.sum(
                func.case([(WorkOrder.status == 'completed', 1)], else_=0)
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
                    'priority': str(stat.priority),  # Convert enum to string
                    'total_orders': stat.total_orders,
                    'completed_orders': stat.completed_orders or 0,
                    'completion_rate': round((stat.completed_orders / stat.total_orders * 100), 1) if stat.total_orders > 0 else 0,
                    'avg_completion_hours': round(float(stat.avg_completion_time_hours), 1) if stat.avg_completion_time_hours else 0
                }
                for stat in maintenance_stats
            ]
        }
    @staticmethod
    def get_operational_efficiency(property_id, start_date, end_date):
        total_rooms = Room.query.filter_by(property_id=property_id).count()
        turnover_times = db.session.query(
            func.avg(
                func.extract('epoch', RoomAssignment.completed_at - RoomAssignment.assigned_at) / 60
            ).label('avg_turnover_minutes')
        ).join(Room).filter(
            Room.property_id == property_id,
            RoomAssignment.completed_at.between(start_date, end_date),
            RoomAssignment.status == 'completed'
        ).scalar()
        request_volume = GuestRequest.query.join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at.between(start_date, end_date)
        ).count()
        return {
            'total_rooms': total_rooms,
            'avg_turnover_minutes': round(float(turnover_times), 1) if turnover_times else 0,
            'daily_request_volume': round(request_volume / 7, 1),
            'efficiency_score': AnalyticsService.calculate_efficiency_score(property_id, start_date, end_date)
        }
    @staticmethod
    def calculate_efficiency_score(property_id, start_date, end_date):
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
        avg_rating = db.session.query(
            func.avg(GuestRequest.guest_rating)
        ).join(Room).filter(
            Room.property_id == property_id,
            GuestRequest.created_at.between(start_date, end_date),
            GuestRequest.guest_rating.isnot(None)
        ).scalar()
        satisfaction_score = (float(avg_rating) / 5) if avg_rating else 0.7
        efficiency_score = (completion_rate * 0.5 + satisfaction_score * 0.5) * 100
        return round(efficiency_score, 1)

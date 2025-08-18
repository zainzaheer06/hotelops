from app import db, socketio, mail
from app.models.notification import Notification, NotificationType, NotificationPriority
from app.models.user import User, UserRole
from flask_mail import Message
from flask import current_app

class NotificationService:
    @staticmethod
    def create_notification(user_id, notification_type, title, message, data=None, priority=NotificationPriority.MEDIUM):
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
        socketio.emit('notification', notification.to_dict(), room=f"user_{user_id}")
        return notification
    @staticmethod
    def notify_guest_request_created(guest_request):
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

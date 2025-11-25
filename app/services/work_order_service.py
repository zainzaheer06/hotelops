from app import db
from app.models.work_order import WorkOrder, WorkOrderType, WorkOrderPriority, WorkOrderStatus
from app.models.user import User, UserRole
from app.models.guest_request import GuestRequest, RequestType
from datetime import datetime, timedelta

class WorkOrderService:
    @staticmethod
    def auto_assign_guest_request(guest_request):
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
        # Try to find available maintenance staff
        available_staff = User.query.filter_by(
            role=UserRole.MAINTENANCE_STAFF,
            property_id=work_order.property_id,
            is_active=True
        ).first()  # Removed the join for now since staff_profile might not exist
        
        if available_staff:
            work_order.assigned_to = available_staff.id
            work_order.assigned_at = datetime.utcnow()
            work_order.status = WorkOrderStatus.ASSIGNED  # Fixed: use enum instead of string
            
            # Set due date based on priority
            priority_hours = {
                WorkOrderPriority.LOW: 72,
                WorkOrderPriority.MEDIUM: 24,
                WorkOrderPriority.HIGH: 8,
                WorkOrderPriority.URGENT: 4,
                WorkOrderPriority.EMERGENCY: 1
            }
            hours = priority_hours.get(work_order.priority, 24)
            work_order.due_date = datetime.utcnow() + timedelta(hours=hours)
            db.session.commit()
        return work_order

    @staticmethod
    def escalate_overdue_work_orders():
        overdue_orders = WorkOrder.query.filter(
            WorkOrder.due_date < datetime.utcnow(),
            WorkOrder.status.in_([WorkOrderStatus.OPEN, WorkOrderStatus.ASSIGNED, WorkOrderStatus.IN_PROGRESS])
        ).all()
        
        for order in overdue_orders:
            supervisor = User.query.filter_by(
                role=UserRole.MAINTENANCE_SUPERVISOR,
                property_id=order.property_id,
                is_active=True
            ).first()
            
            if supervisor:
                try:
                    from app.services.notification_service import NotificationService, NotificationType, NotificationPriority
                    NotificationService.create_notification(
                        user_id=supervisor.id,
                        notification_type=NotificationType.EMERGENCY,
                        title="Overdue Work Order",
                        message=f"Work Order #{order.ticket_number} is overdue",
                        data={'work_order_id': order.id},
                        priority=NotificationPriority.URGENT
                    )
                except ImportError:
                    # Fallback if notification service doesn't exist
                    print(f"Work Order #{order.ticket_number} is overdue - notification service not available")

    @staticmethod
    def get_maintenance_staff_workload(property_id):
        """Get workload distribution for maintenance staff"""
        staff_workload = db.session.query(
            User.id,
            User.first_name,
            User.last_name,
            db.func.count(WorkOrder.id).label('active_orders')
        ).join(
            WorkOrder, User.id == WorkOrder.assigned_to
        ).filter(
            User.property_id == property_id,
            User.role == UserRole.MAINTENANCE_STAFF,
            WorkOrder.status.in_([WorkOrderStatus.ASSIGNED, WorkOrderStatus.IN_PROGRESS])
        ).group_by(User.id, User.first_name, User.last_name).all()
        
        return [
            {
                'staff_id': row.id,
                'name': f"{row.first_name} {row.last_name}",
                'active_orders': row.active_orders
            }
            for row in staff_workload
        ]
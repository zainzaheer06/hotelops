# Import models in the correct order to avoid circular dependencies

# First import base models without foreign key dependencies
from app.models.hotel import Hotel, Property

# Then import models that reference the base models
from app.models.user import User, Staff, Guest, UserRole
from app.models.room import Room, RoomAssignment, RoomStatusHistory, RoomStatus, RoomType

# Finally import models that reference other models
from app.models.work_order import WorkOrder, WorkOrderUpdate, WorkOrderType, WorkOrderPriority, WorkOrderStatus
from app.models.guest_request import GuestRequest, RequestType, RequestStatus
from app.models.notification import Notification, NotificationType, NotificationPriority

__all__ = [
    # Hotel models
    'Hotel', 'Property',
    
    # User models
    'User', 'Staff', 'Guest', 'UserRole',
    
    # Room models
    'Room', 'RoomAssignment', 'RoomStatusHistory', 'RoomStatus', 'RoomType',
    
    # Work order models
    'WorkOrder', 'WorkOrderUpdate', 'WorkOrderType', 'WorkOrderPriority', 'WorkOrderStatus',
    
    # Guest request models
    'GuestRequest', 'RequestType', 'RequestStatus',
    
    # Notification models
    'Notification', 'NotificationType', 'NotificationPriority'
]
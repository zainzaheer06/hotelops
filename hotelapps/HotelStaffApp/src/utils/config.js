export const TASK_STATUS = {
  PENDING: 'pending',
  IN_PROGRESS: 'in_progress',
  COMPLETED: 'completed',
  CANCELLED: 'cancelled',
};

export const TASK_STATUS_LABELS = {
  pending: 'Pending',
  in_progress: 'In Progress',
  completed: 'Completed',
  cancelled: 'Cancelled',
};

export const TASK_STATUS_COLORS = {
  pending: '#f59e0b',
  in_progress: '#3b82f6',
  completed: '#10b981',
  cancelled: '#ef4444',
};

export const REQUEST_STATUS = {
  PENDING: 'pending',
  ACKNOWLEDGED: 'acknowledged',
  IN_PROGRESS: 'in_progress',
  COMPLETED: 'completed',
  CANCELLED: 'cancelled',
};

export const REQUEST_STATUS_LABELS = {
  pending: 'Pending',
  acknowledged: 'Acknowledged',
  in_progress: 'In Progress',
  completed: 'Completed',
  cancelled: 'Cancelled',
};

export const REQUEST_STATUS_COLORS = {
  pending: '#f59e0b',
  acknowledged: '#3b82f6',
  in_progress: '#8b5cf6',
  completed: '#10b981',
  cancelled: '#ef4444',
};

export const PRIORITY_LEVELS = {
  LOW: 'low',
  NORMAL: 'normal',
  HIGH: 'high',
  URGENT: 'urgent',
};

export const PRIORITY_LABELS = {
  low: 'Low',
  normal: 'Normal',
  high: 'High',
  urgent: 'Urgent',
};

export const PRIORITY_COLORS = {
  low: '#64748b',
  normal: '#3b82f6',
  high: '#f59e0b',
  urgent: '#ef4444',
};

export const REQUEST_TYPES = {
  room_service: { name: 'Room Service', icon: 'restaurant' },
  housekeeping: { name: 'Housekeeping', icon: 'bed' },
  maintenance: { name: 'Maintenance', icon: 'construct' },
  concierge: { name: 'Concierge', icon: 'information-circle' },
  restaurant: { name: 'Restaurant', icon: 'fast-food' },
  spa: { name: 'Spa', icon: 'flower' },
  transport: { name: 'Transport', icon: 'car' },
  other: { name: 'Other', icon: 'help-circle' },
};

export const TASK_TYPES = {
  cleaning: { name: 'Room Cleaning', icon: 'bed' },
  maintenance: { name: 'Maintenance', icon: 'construct' },
  inspection: { name: 'Inspection', icon: 'checkmark-circle' },
  delivery: { name: 'Delivery', icon: 'cube' },
  setup: { name: 'Room Setup', icon: 'settings' },
  other: { name: 'Other', icon: 'list' },
};

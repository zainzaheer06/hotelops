import io from 'socket.io-client';
import { API_BASE_URL } from '../utils/config';

class SocketService {
  constructor() {
    this.socket = null;
    this.listeners = new Map();
  }

  connect(userId) {
    if (this.socket?.connected) {
      return;
    }

    // Extract base URL without /api/v1
    const baseUrl = API_BASE_URL.replace('/api/v1', '');
    
    this.socket = io(baseUrl, {
      transports: ['websocket', 'polling'],
      reconnection: true,
      reconnectionDelay: 1000,
      reconnectionAttempts: 5,
    });

    this.socket.on('connect', () => {
      console.log('✅ Socket connected:', this.socket.id);
      
      // Join user-specific room
      if (userId) {
        this.socket.emit('join', { user_id: userId, userId: userId });
      }
    });

    this.socket.on('disconnect', (reason) => {
      console.log('❌ Socket disconnected:', reason);
    });

    this.socket.on('connect_error', (error) => {
      console.error('Socket connection error:', error);
    });

    // Listen for new notifications
    this.socket.on('new_notification', (data) => {
      console.log('🔔 New notification:', data);
      this.notifyListeners('new_notification', data);
    });

    // Listen for request updates
    this.socket.on('request_updated', (data) => {
      console.log('📝 Request updated:', data);
      this.notifyListeners('request_update', data);
    });

    // Listen for request status changes
    this.socket.on('request_status_changed', (data) => {
      console.log('🔄 Request status changed:', JSON.stringify(data, null, 2));
      console.log('🔄 Status:', data.status);
      console.log('🔄 Title:', data.title);
      console.log('🔄 Message:', data.message);
      this.notifyListeners('request_status_changed', data);
    });
  }

  disconnect() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
      this.listeners.clear();
    }
  }

  on(event, callback) {
    if (!this.listeners.has(event)) {
      this.listeners.set(event, []);
    }
    this.listeners.get(event).push(callback);
  }

  off(event, callback) {
    if (this.listeners.has(event)) {
      const callbacks = this.listeners.get(event);
      const index = callbacks.indexOf(callback);
      if (index > -1) {
        callbacks.splice(index, 1);
      }
    }
  }

  notifyListeners(event, data) {
    if (this.listeners.has(event)) {
      this.listeners.get(event).forEach(callback => callback(data));
    }
  }

  emit(event, data) {
    if (this.socket?.connected) {
      this.socket.emit(event, data);
    }
  }
}

export const socketService = new SocketService();

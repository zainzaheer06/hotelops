import * as Notifications from 'expo-notifications';
import { Platform } from 'react-native';
import io from 'socket.io-client';
import { store } from '../store/store';
import { addTask, updateTask } from '../store/store';
import { addRequest, updateRequest } from '../store/store';
import { addNotification } from '../store/store';

const SOCKET_URL = 'http://192.168.100.58:5000';

class NotificationServiceClass {
  constructor() {
    this.socket = null;
    this.notificationListener = null;
    this.responseListener = null;
  }

  async initialize() {
    // Configure notifications
    await Notifications.setNotificationHandler({
      handleNotification: async () => ({
        shouldShowAlert: true,
        shouldPlaySound: true,
        shouldSetBadge: true,
      }),
    });

    // Request permissions
    await this.requestPermissions();

    // Setup notification listeners
    this.setupNotificationListeners();

    // Connect to socket
    this.connectSocket();
  }

  async requestPermissions() {
    if (Platform.OS === 'android') {
      await Notifications.setNotificationChannelAsync('default', {
        name: 'default',
        importance: Notifications.AndroidImportance.MAX,
        vibrationPattern: [0, 250, 250, 250],
        lightColor: '#2563eb',
      });
    }

    const { status: existingStatus } = await Notifications.getPermissionsAsync();
    let finalStatus = existingStatus;

    if (existingStatus !== 'granted') {
      const { status } = await Notifications.requestPermissionsAsync();
      finalStatus = status;
    }

    if (finalStatus !== 'granted') {
      console.warn('Failed to get push notification permissions');
      return false;
    }

    return true;
  }

  setupNotificationListeners() {
    // Handle notification received while app is in foreground
    this.notificationListener = Notifications.addNotificationReceivedListener(notification => {
      console.log('Notification received:', notification);
    });

    // Handle notification tapped
    this.responseListener = Notifications.addNotificationResponseReceivedListener(response => {
      console.log('Notification tapped:', response);
      // Navigate to relevant screen based on notification data
      const data = response.notification.request.content.data;
      if (data && data.type === 'task' && data.id) {
        console.log('Task notification tapped, task ID:', data.id);
        // Navigation will be handled by the app when it opens
        // Store the task ID for navigation after app opens
      }
    });
  }

  connectSocket() {
    const state = store.getState();
    const token = state.auth.token;
    const userId = state.auth.user?.id;

    if (!token || !userId) {
      console.log('No token or user ID, skipping socket connection');
      return;
    }

    this.socket = io(SOCKET_URL, {
      auth: { token },
      transports: ['websocket'],
    });

    this.socket.on('connect', () => {
      console.log('Socket connected');
      const propertyId = state.auth.user?.property_id || 1;
      // Join user's room and property room
      this.socket.emit('join', { userId, property_id: propertyId });
      console.log('Joined rooms - User:', userId, 'Property:', propertyId);
    });

    this.socket.on('disconnect', () => {
      console.log('Socket disconnected');
    });

    // Listen for new tasks
    this.socket.on('new_task', (data) => {
      console.log('New task received:', data);
      const task = {
        id: data.task_id || data.id,
        title: data.title,
        description: data.description,
        type: data.type,
        status: data.status || 'acknowledged',
        room: { number: data.room_number }
      };
      store.dispatch(addTask(task));
      
      // Show detailed notification
      const notificationTitle = 'New Task Assigned';
      const notificationBody = `${data.title} - Room ${data.room_number}`;
      this.showNotification(notificationTitle, notificationBody, { type: 'task', id: task.id });
    });

    // Listen for task updates
    this.socket.on('task_updated', (data) => {
      console.log('Task updated:', data);
      store.dispatch(updateTask(data.task));
    });

    // Listen for new guest requests
    this.socket.on('new_guest_request', (data) => {
      console.log('New guest request:', data);
      store.dispatch(addRequest(data.request));
      this.showNotification('New Guest Request', data.request.title, { type: 'request', id: data.request.id });
    });

    // Listen for request updates
    this.socket.on('request_updated', (data) => {
      console.log('Request updated:', data);
      store.dispatch(updateRequest(data.request));
    });

    // Listen for request assignments
    this.socket.on('request_assigned', (data) => {
      console.log('Request assigned:', data);
      
      // Check if this assignment is for the current user
      const currentUserId = store.getState().auth.user?.id;
      if (data.assigned_to_id === currentUserId) {
        // Create task from assignment with full details
        const task = {
          id: data.request_id,
          title: data.title,
          description: data.description || '',
          type: data.type,
          status: 'acknowledged',
          priority: data.priority || 'normal',
          created_at: new Date().toISOString(),
          room: { 
            id: data.room_id,
            number: data.room_number 
          },
          guest: data.guest || null
        };
        
        // Add task to store
        store.dispatch(addTask(task));
        
        // Show detailed notification
        const notificationTitle = 'New Task Assigned';
        const notificationBody = `${data.title} - Room ${data.room_number}`;
        this.showNotification(notificationTitle, notificationBody, { type: 'task', id: data.request_id });
        
        // Trigger a refresh of tasks list
        console.log('Task added to store, should appear in My Tasks');
      }
    });

    // Listen for general notifications
    this.socket.on('notification', (data) => {
      console.log('Notification received:', data);
      store.dispatch(addNotification(data));
      this.showNotification(data.title, data.message, data.data);
    });
  }

  async showNotification(title, body, data = {}) {
    await Notifications.scheduleNotificationAsync({
      content: {
        title,
        body,
        data,
        sound: true,
      },
      trigger: null, // Show immediately
    });
  }

  disconnectSocket() {
    if (this.socket) {
      this.socket.disconnect();
      this.socket = null;
    }
  }

  cleanup() {
    if (this.notificationListener) {
      Notifications.removeNotificationSubscription(this.notificationListener);
    }
    if (this.responseListener) {
      Notifications.removeNotificationSubscription(this.responseListener);
    }
    this.disconnectSocket();
  }
}

export const NotificationService = new NotificationServiceClass();

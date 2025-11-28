import { configureStore, createSlice } from '@reduxjs/toolkit';

// Auth Slice
const authSlice = createSlice({
  name: 'auth',
  initialState: {
    user: null,
    token: null,
    isLoading: false,
    error: null,
  },
  reducers: {
    loginStart: (state) => {
      state.isLoading = true;
      state.error = null;
    },
    loginSuccess: (state, action) => {
      state.isLoading = false;
      state.user = action.payload.user;
      state.token = action.payload.token;
      state.error = null;
    },
    loginError: (state, action) => {
      state.isLoading = false;
      state.error = action.payload;
    },
    logout: (state) => {
      state.user = null;
      state.token = null;
      state.error = null;
    },
    updateUser: (state, action) => {
      state.user = { ...state.user, ...action.payload };
    },
  },
});

// Tasks Slice
const tasksSlice = createSlice({
  name: 'tasks',
  initialState: {
    tasks: [],
    isLoading: false,
    error: null,
    filter: 'all', // all, pending, in_progress, completed
  },
  reducers: {
    setTasks: (state, action) => {
      state.tasks = action.payload;
      state.isLoading = false;
    },
    addTask: (state, action) => {
      state.tasks.unshift(action.payload);
    },
    updateTask: (state, action) => {
      const index = state.tasks.findIndex(t => t.id === action.payload.id);
      if (index !== -1) {
        state.tasks[index] = { ...state.tasks[index], ...action.payload };
      }
    },
    removeTask: (state, action) => {
      state.tasks = state.tasks.filter(t => t.id !== action.payload);
    },
    setFilter: (state, action) => {
      state.filter = action.payload;
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
    setError: (state, action) => {
      state.error = action.payload;
      state.isLoading = false;
    },
  },
});

// Requests Slice
const requestsSlice = createSlice({
  name: 'requests',
  initialState: {
    requests: [],
    isLoading: false,
    error: null,
    unreadCount: 0,
  },
  reducers: {
    setRequests: (state, action) => {
      state.requests = action.payload;
      state.isLoading = false;
    },
    addRequest: (state, action) => {
      state.requests.unshift(action.payload);
      state.unreadCount += 1;
    },
    updateRequest: (state, action) => {
      const index = state.requests.findIndex(r => r.id === action.payload.id);
      if (index !== -1) {
        state.requests[index] = { ...state.requests[index], ...action.payload };
      }
    },
    markAsRead: (state, action) => {
      const request = state.requests.find(r => r.id === action.payload);
      if (request && !request.read) {
        request.read = true;
        state.unreadCount = Math.max(0, state.unreadCount - 1);
      }
    },
    setUnreadCount: (state, action) => {
      state.unreadCount = action.payload;
    },
    setLoading: (state, action) => {
      state.isLoading = action.payload;
    },
    setError: (state, action) => {
      state.error = action.payload;
      state.isLoading = false;
    },
  },
});

// Notifications Slice
const notificationsSlice = createSlice({
  name: 'notifications',
  initialState: {
    notifications: [],
    unreadCount: 0,
  },
  reducers: {
    addNotification: (state, action) => {
      state.notifications.unshift(action.payload);
      state.unreadCount += 1;
    },
    markNotificationRead: (state, action) => {
      const notification = state.notifications.find(n => n.id === action.payload);
      if (notification && !notification.read) {
        notification.read = true;
        state.unreadCount = Math.max(0, state.unreadCount - 1);
      }
    },
    clearNotifications: (state) => {
      state.notifications = [];
      state.unreadCount = 0;
    },
  },
});

export const { loginStart, loginSuccess, loginError, logout, updateUser } = authSlice.actions;
export const { setTasks, addTask, updateTask, removeTask, setFilter, setLoading: setTasksLoading, setError: setTasksError } = tasksSlice.actions;
export const { setRequests, addRequest, updateRequest, markAsRead, setUnreadCount, setLoading: setRequestsLoading, setError: setRequestsError } = requestsSlice.actions;
export const { 
  addNotification, 
  markNotificationRead: markNotificationAsRead, 
  clearNotifications: clearAllNotifications 
} = notificationsSlice.actions;

export const store = configureStore({
  reducer: {
    auth: authSlice.reducer,
    tasks: tasksSlice.reducer,
    requests: requestsSlice.reducer,
    notifications: notificationsSlice.reducer,
  },
});

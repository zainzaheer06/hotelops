import { configureStore, createSlice } from '@reduxjs/toolkit';

// Auth slice
const authSlice = createSlice({
  name: 'auth',
  initialState: {
    user: null,
    isLoggedIn: false,
    loading: false,
    error: null,
  },
  reducers: {
    loginStart: (state) => {
      state.loading = true;
      state.error = null;
    },
    loginSuccess: (state, action) => {
      state.user = action.payload;
      state.isLoggedIn = true;
      state.loading = false;
    },
    loginError: (state, action) => {
      state.error = action.payload;
      state.loading = false;
    },
    logout: (state) => {
      state.user = null;
      state.isLoggedIn = false;
    },
  },
});

// Requests slice
const requestsSlice = createSlice({
  name: 'requests',
  initialState: {
    services: [],
    userRequests: [],
    loading: false,
  },
  reducers: {
    setServices: (state, action) => {
      state.services = action.payload;
    },
    setUserRequests: (state, action) => {
      state.userRequests = action.payload;
    },
    addRequest: (state, action) => {
      state.userRequests.push(action.payload.request);
    },
    setLoading: (state, action) => {
      state.loading = action.payload;
    },
  },
});

// Notifications slice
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
    markAsRead: (state, action) => {
      const notification = state.notifications.find(n => n.id === action.payload);
      if (notification && !notification.read) {
        notification.read = true;
        state.unreadCount = Math.max(0, state.unreadCount - 1);
      }
    },
    markAllAsRead: (state) => {
      state.notifications.forEach(n => n.read = true);
      state.unreadCount = 0;
    },
    clearNotifications: (state) => {
      state.notifications = [];
      state.unreadCount = 0;
    },
  },
});

export const { loginStart, loginSuccess, loginError, logout } = authSlice.actions;
export const { setServices, setUserRequests, addRequest, setLoading } = requestsSlice.actions;
export const { addNotification, markAsRead, markAllAsRead, clearNotifications } = notificationsSlice.actions;

export const store = configureStore({
  reducer: {
    auth: authSlice.reducer,
    requests: requestsSlice.reducer,
    notifications: notificationsSlice.reducer,
  },
});
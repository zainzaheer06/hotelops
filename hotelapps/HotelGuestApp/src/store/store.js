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

export const { loginStart, loginSuccess, loginError, logout } = authSlice.actions;
export const { setServices, setUserRequests, addRequest, setLoading } = requestsSlice.actions;

export const store = configureStore({
  reducer: {
    auth: authSlice.reducer,
    requests: requestsSlice.reducer,
  },
});
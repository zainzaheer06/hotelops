import * as SecureStore from 'expo-secure-store';

const API_BASE_URL = 'http://192.168.100.58:5000/api/v1';

class ApiService {
  constructor() {
    this.token = null;
  }

  async setToken(token) {
    this.token = token;
    await SecureStore.setItemAsync('authToken', token);
  }

  async getToken() {
    if (!this.token) {
      this.token = await SecureStore.getItemAsync('authToken');
    }
    return this.token;
  }

  async clearToken() {
    this.token = null;
    await SecureStore.deleteItemAsync('authToken');
  }

  async request(endpoint, options = {}) {
    const token = await this.getToken();
    
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    if (token) {
      headers['Authorization'] = `Bearer ${token}`;
    }

    const config = {
      ...options,
      headers,
    };

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || data.message || 'Request failed');
      }

      return data;
    } catch (error) {
      console.error('API Error:', error);
      throw error;
    }
  }

  // Auth endpoints
  async login(email, password) {
    const data = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });

    // Handle both token formats (token or access_token)
    const token = data.token || data.access_token;
    if (token) {
      await this.setToken(token);
    }

    return data;
  }

  async logout() {
    await this.clearToken();
  }

  // Tasks endpoints
  async getTasks(status = null) {
    const query = status ? `?status=${status}` : '';
    return await this.request(`/staff/tasks${query}`);
  }

  async getTaskById(taskId) {
    return await this.request(`/staff/tasks/${taskId}`);
  }

  async updateTaskStatus(taskId, status, notes = '') {
    return await this.request(`/staff/tasks/${taskId}/status`, {
      method: 'POST',
      body: JSON.stringify({ status, notes }),
    });
  }

  async startTask(taskId) {
    return await this.request(`/staff/tasks/${taskId}/start`, {
      method: 'POST',
    });
  }

  async completeTask(taskId, notes = '') {
    return await this.request(`/staff/tasks/${taskId}/complete`, {
      method: 'POST',
      body: JSON.stringify({ notes }),
    });
  }

  // Guest Requests endpoints
  async getRequests(status = null) {
    const query = status ? `?status=${status}` : '';
    return await this.request(`/staff/requests${query}`);
  }

  async getRequestById(requestId) {
    return await this.request(`/staff/requests/${requestId}`);
  }

  async acknowledgeRequest(requestId) {
    return await this.request(`/staff/requests/${requestId}/acknowledge`, {
      method: 'POST',
    });
  }

  async updateRequestStatus(requestId, status, notes = '') {
    return await this.request(`/staff/requests/${requestId}/status`, {
      method: 'POST',
      body: JSON.stringify({ status, notes }),
    });
  }

  async completeRequest(requestId, notes = '') {
    return await this.request(`/staff/requests/${requestId}/complete`, {
      method: 'POST',
      body: JSON.stringify({ notes }),
    });
  }

  // Profile endpoints
  async getProfile() {
    return await this.request('/staff/profile');
  }

  async updateProfile(data) {
    return await this.request('/staff/profile', {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  }

  // Stats endpoints
  async getStats() {
    return await this.request('/staff/stats');
  }

  async getManagerStats() {
    return await this.request('/staff/manager/stats');
  }

  async getSupervisorStats() {
    return await this.request('/staff/supervisor/stats');
  }

  // Supervisor endpoints
  async getUnassignedRooms() {
    return await this.request('/staff/manager/rooms');
  }

  async getStaffList() {
    return await this.request('/staff/manager/staff');
  }

  async assignRooms(assignments) {
    return await this.request('/supervisor/assign-rooms', {
      method: 'POST',
      body: JSON.stringify({ assignments }),
    });
  }

  async autoAssignRooms() {
    return await this.request('/supervisor/auto-assign', {
      method: 'POST',
    });
  }

  async getTodaysAssignments() {
    return await this.request('/supervisor/assignments/today');
  }

  async toggleAvailability() {
    return await this.request('/staff/toggle-availability', {
      method: 'POST',
    });
  }
}

export const apiService = new ApiService();

import * as SecureStore from 'expo-secure-store';
import { API_BASE_URL } from '../utils/config';

class ApiService {
  async getToken() {
    try {
      return await SecureStore.getItemAsync('access_token');
    } catch (error) {
      return null;
    }
  }

  async setTokens(accessToken, refreshToken) {
    try {
      await SecureStore.setItemAsync('access_token', accessToken);
      await SecureStore.setItemAsync('refresh_token', refreshToken);
    } catch (error) {
      console.error('Error storing tokens:', error);
    }
  }

  async request(endpoint, options = {}) {
    const token = await this.getToken();
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...(token && { Authorization: `Bearer ${token}` }),
      },
      ...options,
    };

    try {
      const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.error || 'Request failed');
      }

      return data;
    } catch (error) {
      throw error;
    }
  }

  // Auth methods
  async login(email, password) {
    const data = await this.request('/auth/login', {
      method: 'POST',
      body: JSON.stringify({ email, password }),
    });

    if (data.access_token) {
      await this.setTokens(data.access_token, data.refresh_token);
    }

    return data;
  }

  // Guest request methods
  async getServices() {
    return await this.request('/guest/services');
  }

  async createRequest(requestData) {
    return await this.request('/guest/requests', {
      method: 'POST',
      body: JSON.stringify(requestData),
    });
  }

  async getRequests() {
    return await this.request('/guest/requests');
  }

  async submitFeedback(requestId, rating, feedback) {
    return await this.request(`/guest/requests/${requestId}/feedback`, {
      method: 'POST',
      body: JSON.stringify({ rating, feedback }),
    });
  }
}

export const apiService = new ApiService();
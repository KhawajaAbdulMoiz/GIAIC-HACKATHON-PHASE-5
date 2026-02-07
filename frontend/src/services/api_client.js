// API client for backend communication
import AuthService from './auth_service';

class ApiClient {
  constructor(baseURL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api') {
    this.baseURL = baseURL;
    this.authService = AuthService;
  }

  // Generic request method
  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    
    // Set default headers
    const headers = {
      'Content-Type': 'application/json',
      ...options.headers,
    };

    // Add auth header if user is authenticated
    if (this.authService.isAuthenticated()) {
      headers.Authorization = `Bearer ${this.authService.getAuthToken()}`;
    }

    // Prepare request options
    const requestOptions = {
      headers,
      ...options,
    };

    try {
      const response = await fetch(url, requestOptions);

      // Handle unauthorized responses
      if (response.status === 401) {
        this.authService.logout();
        window.location.href = '/login'; // Redirect to login
        return;
      }

      // Check if response is OK
      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        throw new Error(errorData.message || `HTTP error! status: ${response.status}`);
      }

      // Return JSON response
      return await response.json();
    } catch (error) {
      console.error(`API request error for ${url}:`, error);
      throw error;
    }
  }

  // User-related API methods
  async getUserProfile() {
    return this.request('/users/profile');
  }

  async updateUserProfile(userData) {
    return this.request('/users/profile', {
      method: 'PUT',
      body: JSON.stringify(userData),
    });
  }

  // Task-related API methods
  async getTasks(filters = {}) {
    const queryParams = new URLSearchParams(filters).toString();
    const endpoint = queryParams ? `/tasks?${queryParams}` : '/tasks';
    return this.request(endpoint);
  }

  async createTask(taskData) {
    return this.request('/tasks', {
      method: 'POST',
      body: JSON.stringify(taskData),
    });
  }

  async getTaskById(taskId) {
    return this.request(`/tasks/${taskId}`);
  }

  async updateTask(taskId, taskData) {
    return this.request(`/tasks/${taskId}`, {
      method: 'PUT',
      body: JSON.stringify(taskData),
    });
  }

  async deleteTask(taskId) {
    return this.request(`/tasks/${taskId}`, {
      method: 'DELETE',
    });
  }

  async completeTask(taskId) {
    return this.request(`/tasks/${taskId}/complete`, {
      method: 'POST',
    });
  }

  // Tag-related API methods
  async getTags() {
    return this.request('/tags');
  }

  async createTag(tagData) {
    return this.request('/tags', {
      method: 'POST',
      body: JSON.stringify(tagData),
    });
  }

  // Other utility methods
  async ping() {
    try {
      const response = await this.request('/health');
      return response.status === 'ok';
    } catch (error) {
      console.error('Health check failed:', error);
      return false;
    }
  }
}

// Export singleton instance
export default new ApiClient();
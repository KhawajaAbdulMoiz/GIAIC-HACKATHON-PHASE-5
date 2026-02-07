// Frontend authentication service for handling user authentication
class AuthService {
  constructor() {
    this.tokenKey = 'todo-chatbot-auth-token';
    this.userKey = 'todo-chatbot-user-data';
  }

  // Store authentication token and user data
  setAuthToken(token) {
    localStorage.setItem(this.tokenKey, token);
  }

  getAuthToken() {
    return localStorage.getItem(this.tokenKey);
  }

  removeAuthToken() {
    localStorage.removeItem(this.tokenKey);
  }

  setCurrentUser(userData) {
    localStorage.setItem(this.userKey, JSON.stringify(userData));
  }

  getCurrentUser() {
    const userData = localStorage.getItem(this.userKey);
    return userData ? JSON.parse(userData) : null;
  }

  removeCurrentUser() {
    localStorage.removeItem(this.userKey);
  }

  // Check if user is authenticated
  isAuthenticated() {
    const token = this.getAuthToken();
    if (!token) {
      return false;
    }

    // Check if token is expired (decode JWT to check exp claim)
    try {
      const payload = this.decodeToken(token);
      const currentTime = Math.floor(Date.now() / 1000);
      return payload.exp > currentTime;
    } catch (error) {
      console.error('Error decoding token:', error);
      return false;
    }
  }

  // Decode JWT token to get payload
  decodeToken(token) {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split('')
        .map(c => '%' + ('00' + c.charCodeAt(0).toString(16)).slice(-2))
        .join('')
    );

    return JSON.parse(jsonPayload);
  }

  // Login user
  async login(email, password) {
    try {
      const response = await fetch('/api/users/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      });

      if (!response.ok) {
        throw new Error(`Login failed: ${response.statusText}`);
      }

      const data = await response.json();
      
      // Store token and user data
      this.setAuthToken(data.access_token);
      this.setCurrentUser(data.user);
      
      return data;
    } catch (error) {
      console.error('Login error:', error);
      throw error;
    }
  }

  // Register user
  async register(userData) {
    try {
      const response = await fetch('/api/users/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      });

      if (!response.ok) {
        throw new Error(`Registration failed: ${response.statusText}`);
      }

      const data = await response.json();
      
      // Store token and user data
      this.setAuthToken(data.access_token);
      this.setCurrentUser(data.user);
      
      return data;
    } catch (error) {
      console.error('Registration error:', error);
      throw error;
    }
  }

  // Logout user
  logout() {
    this.removeAuthToken();
    this.removeCurrentUser();
  }

  // Get authentication headers
  getAuthHeaders() {
    const token = this.getAuthToken();
    return {
      'Authorization': `Bearer ${token}`,
      'Content-Type': 'application/json',
    };
  }

  // Refresh token if needed
  async refreshToken() {
    // In a real implementation, you would have a refresh token mechanism
    // For now, we'll just return the current token if it's still valid
    if (this.isAuthenticated()) {
      return this.getAuthToken();
    }
    
    // If token is expired, user needs to log in again
    this.logout();
    throw new Error('Token expired, please log in again');
  }
}

// Export singleton instance
export default new AuthService();
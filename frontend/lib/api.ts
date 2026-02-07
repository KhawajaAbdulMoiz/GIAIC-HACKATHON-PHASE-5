'use client';

import { Task } from "./types";

// Base API client with JWT token attachment
class ApiClient {
  private baseUrl: string;
  private readonly headers: HeadersInit;

  constructor() {
    this.baseUrl =
      process.env.NEXT_PUBLIC_API_BASE_URL ||
      'h';

    this.headers = {
      'Content-Type': 'application/json',
    };
  }

  // ✅ Get JWT token from localStorage (client-safe)
  private getJwtToken(): string | null {
    if (typeof window === 'undefined') return null;
    return localStorage.getItem('auth_token');
  }

  // Generic request method that adds JWT token
  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseUrl}${endpoint}`;

    // Get token from localStorage
    const token = this.getJwtToken();

    const headers: HeadersInit = {
      ...this.headers,
      ...options.headers,
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
    };

    try {
      const response = await fetch(url, {
        ...options,
        headers,
      });

      if (!response.ok) {
        let errorMessage = `HTTP error! status: ${response.status}`;

        try {
          const errorData = await response.json();

          // Handle different possible error response formats
          if (typeof errorData === 'string') {
            errorMessage = errorData;
          } else if (errorData && typeof errorData === 'object') {
            // Check for common error response properties
            errorMessage = errorData.detail ||
              errorData.message ||
              errorData.error ||
              (Array.isArray(errorData) ? errorData.join(', ') :
                errorData.errors ? Object.values(errorData.errors).flat().join(', ') :
                  JSON.stringify(errorData));
          }
        } catch (parseError) {
          // If parsing fails, use status text or default message
          errorMessage = response.statusText || `HTTP error! status: ${response.status}`;
        }

        console.error(`API request failed: ${errorMessage}`);
        throw new Error(errorMessage);
      }

      // DELETE requests may not return body
      if (response.status === 204) {
        return {} as T;
      }

      return response.json();
    } catch (error) {
      // Log the error and re-throw
      console.error(`Request to ${url} failed:`, error);
      throw error;
    }
  }

  // ---------------- AUTH ----------------

  async register(userData: { email: string; password: string }) {
    const res = await fetch(`${this.baseUrl}/auth/register`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(userData),
    });

    if (!res.ok) {
      let errorMessage = `HTTP error! status: ${res.status}`;

      try {
        const errorData = await res.json();

        // Handle different possible error response formats
        if (typeof errorData === 'string') {
          errorMessage = errorData;
        } else if (errorData && typeof errorData === 'object') {
          // Check for common error response properties
          errorMessage = errorData.detail ||
            errorData.message ||
            errorData.error ||
            (Array.isArray(errorData) ? errorData.join(', ') :
              errorData.errors ? Object.values(errorData.errors).flat().join(', ') :
                JSON.stringify(errorData));
        }
      } catch (parseError) {
        // If parsing fails, use status text or default message
        errorMessage = res.statusText || `HTTP error! status: ${res.status}`;
      }

      throw new Error(errorMessage);
    }

    const data = await res.json();

    // Extract token following canonical contract: response.data.token
    const token = data?.data?.token;

    if (!token) {
      throw new Error('No token received from server');
    }

    // ✅ Store token after register
    localStorage.setItem('auth_token', token);
    return data;
  }

  async login(credentials: { email: string; password: string }) {
    const res = await fetch(`${this.baseUrl}/auth/login`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(credentials),
    });

    if (!res.ok) {
      let errorMessage = `HTTP error! status: ${res.status}`;

      try {
        const errorData = await res.json();

        // Handle different possible error response formats
        if (typeof errorData === 'string') {
          errorMessage = errorData;
        } else if (errorData && typeof errorData === 'object') {
          // Check for common error response properties
          errorMessage = errorData.detail ||
            errorData.message ||
            errorData.error ||
            (Array.isArray(errorData) ? errorData.join(', ') :
              errorData.errors ? Object.values(errorData.errors).flat().join(', ') :
                JSON.stringify(errorData));
        }
      } catch (parseError) {
        // If parsing fails, use status text or default message
        errorMessage = res.statusText || `HTTP error! status: ${res.status}`;
      }

      throw new Error(errorMessage);
    }

    const data = await res.json();

    // Extract token following canonical contract: response.data.token
    const token = data?.data?.token;

    if (!token) {
      throw new Error('No token received from server');
    }

    // ✅ Store token after login
    localStorage.setItem('auth_token', token);
    return data;
  }

  async logout() {
    const token = this.getJwtToken();

    if (token) {
      try {
        const response = await fetch(`${this.baseUrl}/auth/logout`, {
          method: 'POST',
          headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json',
          },
        });

        // Don't throw an error if logout fails, just log it
        if (!response.ok) {
          console.warn('Logout API call failed:', response.status, response.statusText);
        }
      } catch (error) {
        console.error('Logout error:', error);
        // Continue with local cleanup even if server logout fails
      }
    }

    localStorage.removeItem('auth_token');
    // Also remove from cookies
    document.cookie = 'auth_token=; path=/; expires=Thu, 01 Jan 1970 00:00:00 GMT; SameSite=Lax';
  }


  // ---------------- TASKS ----------------

  async getTasks(filters?: {
    status?: string;
    priority?: string;
    tag?: string;
    due_after?: string;
    due_before?: string;
    search?: string;
    sort_by?: string;
    order?: string;
  }) {
    const params = new URLSearchParams();
    if (filters) {
      Object.entries(filters).forEach(([key, value]) => {
        if (value !== undefined && value !== null && value !== '') {
          params.append(key, value);
        }
      });
    }
    const queryString = params.toString();
    const endpoint = queryString ? `/tasks?${queryString}` : '/tasks';
    return this.request<any[]>(endpoint);
  }

  async createTask(taskData: {
    title: string;
    description?: string | null;
    completed?: boolean;
    priority?: string;
    due_date?: string | null;
    reminder_time?: string | null;
    recurrence_rule?: string | null;
  }): Promise<Task> {
    // Process datetime fields to be timezone-naive for PostgreSQL compatibility
    const processDate = (dateStr: string | null | undefined): string | null => {
      if (!dateStr) return null;
      try {
        const date = new Date(dateStr);
        if (isNaN(date.getTime())) return null;
        // Return ISO string without timezone (timezone-naive)
        return date.toISOString().slice(0, 19).replace('T', ' ');
      } catch {
        return null;
      }
    };

    const cleanedData = {
      ...taskData,
      due_date: processDate(taskData.due_date),
      reminder_time: processDate(taskData.reminder_time),
    };

    const data = await this.request<any>('/tasks', {
      method: 'POST',
      body: JSON.stringify(cleanedData),
    });

    const task = data?.task ?? data?.data ?? data;

    if (!task?.id) {
      throw new Error('Invalid task response: missing id');
    }

    return {
      id: String(task.id),
      title: task.title,
      description: task.description || '',
      completed: task.completed ?? false,
      user_id: task.user_id,
      priority: task.priority || 'medium',
      due_date: task.due_date || null,
      reminder_time: task.reminder_time || null,
      recurrence_rule: task.recurrence_rule || null,
      parent_task_id: task.parent_task_id || null,
      next_occurrence_id: task.next_occurrence_id || null,
      tags: task.tags || [],
      created_at: task.created_at,
      updated_at: task.updated_at,
    };
  }


  async getTask(taskId: string) {
    return this.request<{ task: any }>(`/tasks/${taskId}`);
  }

  async updateTask(
    taskId: string,
    taskData: {
      title?: string;
      description?: string;
      completed?: boolean;
      priority?: string;
      due_date?: string | null;
      reminder_time?: string | null;
      recurrence_rule?: string | null;
    }
  ): Promise<Task> {
    // Process datetime fields to be timezone-naive for PostgreSQL compatibility
    const processDate = (dateStr: string | null | undefined): string | null => {
      if (!dateStr) return null;
      try {
        const date = new Date(dateStr);
        if (isNaN(date.getTime())) return null;
        // Return ISO string without timezone (timezone-naive)
        return date.toISOString().slice(0, 19).replace('T', ' ');
      } catch {
        return null;
      }
    };

    const cleanedData = {
      ...taskData,
      due_date: processDate(taskData.due_date),
      reminder_time: processDate(taskData.reminder_time),
    };

    const data = await this.request<any>(`/tasks/${taskId}`, {
      method: 'PUT',
      body: JSON.stringify(cleanedData),
    });

    const task = data?.task ?? data?.data ?? data;

    if (!task?.id) {
      throw new Error('Invalid task response: missing id');
    }

    return {
      id: String(task.id),
      title: task.title,
      description: task.description || null,
      completed: task.completed ?? false,
      user_id: task.user_id,
      priority: task.priority || 'medium',
      due_date: task.due_date || null,
      reminder_time: task.reminder_time || null,
      recurrence_rule: task.recurrence_rule || null,
      parent_task_id: task.parent_task_id || null,
      next_occurrence_id: task.next_occurrence_id || null,
      tags: task.tags || [],
      created_at: task.created_at,
      updated_at: task.updated_at,
    };
  }

  async deleteTask(taskId: string) {
    return this.request(`/tasks/${taskId}`, {
      method: 'DELETE',
    });
  }

async toggleTaskCompletion(taskId: string) {
return this.request<Task>(
  `/tasks/${taskId}/toggle`,
  { method: 'PATCH' }
);
}

// ---------------- CHAT ----------------

async sendChatMessage(
  userId: string,
  message: string,
  conversationId?: string | null
) {
  return this.request<{
    conversation_id: string;
    response: string;
    tool_calls: any[];
    timestamp: string;
  }>(`/${userId}/chat`, {
    method: 'POST',
    body: JSON.stringify({
      message,
      conversation_id: conversationId
    }),
  });
}

}

export const apiClient = new ApiClient();

// Frontend service for handling reminder functionality
class ReminderService {
  constructor(apiClient) {
    this.apiClient = apiClient;
  }

  /**
   * Schedule a reminder for a task
   * @param {string} taskId - The ID of the task
   * @param {Date|string} reminderTime - The time to send the reminder
   * @param {string} reminderType - The type of reminder (e.g., 'due_date', 'custom')
   * @returns {Promise<Object>} The created reminder object
   */
  async scheduleReminder(taskId, reminderTime, reminderType = 'custom') {
    try {
      // Format the reminder time to ISO string if it's a Date object
      const formattedTime = typeof reminderTime === 'string' ? reminderTime : reminderTime.toISOString();
      
      const reminderData = {
        task_id: taskId,
        scheduled_time: formattedTime,
        type: reminderType
      };

      // In a real implementation, this would call the API to schedule the reminder
      // For now, we'll simulate the API call
      const response = await this.apiClient.post('/reminders', reminderData);
      
      return response.data;
    } catch (error) {
      console.error('Error scheduling reminder:', error);
      throw error;
    }
  }

  /**
   * Get all reminders for a specific task
   * @param {string} taskId - The ID of the task
   * @returns {Promise<Array>} List of reminders for the task
   */
  async getTaskReminders(taskId) {
    try {
      // In a real implementation, this would call the API to get reminders for a task
      // For now, we'll simulate the API call
      const response = await this.apiClient.get(`/tasks/${taskId}/reminders`);
      
      return response.data;
    } catch (error) {
      console.error('Error fetching task reminders:', error);
      throw error;
    }
  }

  /**
   * Get all reminders for the authenticated user
   * @returns {Promise<Array>} List of reminders for the user
   */
  async getUserReminders() {
    try {
      // In a real implementation, this would call the API to get user's reminders
      // For now, we'll simulate the API call
      const response = await this.apiClient.get('/reminders');
      
      return response.data;
    } catch (error) {
      console.error('Error fetching user reminders:', error);
      throw error;
    }
  }

  /**
   * Update a reminder
   * @param {string} reminderId - The ID of the reminder to update
   * @param {Object} reminderData - The updated reminder data
   * @returns {Promise<Object>} The updated reminder object
   */
  async updateReminder(reminderId, reminderData) {
    try {
      // In a real implementation, this would call the API to update the reminder
      // For now, we'll simulate the API call
      const response = await this.apiClient.put(`/reminders/${reminderId}`, reminderData);
      
      return response.data;
    } catch (error) {
      console.error('Error updating reminder:', error);
      throw error;
    }
  }

  /**
   * Delete a reminder
   * @param {string} reminderId - The ID of the reminder to delete
   * @returns {Promise<boolean>} True if the reminder was deleted successfully
   */
  async deleteReminder(reminderId) {
    try {
      // In a real implementation, this would call the API to delete the reminder
      // For now, we'll simulate the API call
      await this.apiClient.delete(`/reminders/${reminderId}`);
      
      return true;
    } catch (error) {
      console.error('Error deleting reminder:', error);
      throw error;
    }
  }

  /**
   * Format a date for display
   * @param {Date|string} date - The date to format
   * @returns {string} Formatted date string
   */
  formatDate(date) {
    const dateObj = typeof date === 'string' ? new Date(date) : date;
    return dateObj.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  }

  /**
   * Check if a reminder is overdue
   * @param {Date|string} reminderTime - The time of the reminder
   * @returns {boolean} True if the reminder is overdue
   */
  isOverdue(reminderTime) {
    const reminderDate = typeof reminderTime === 'string' ? new Date(reminderTime) : reminderTime;
    return reminderDate < new Date();
  }

  /**
   * Calculate time remaining until reminder
   * @param {Date|string} reminderTime - The time of the reminder
   * @returns {Object} Object with time remaining in different units
   */
  getTimeRemaining(reminderTime) {
    const reminderDate = typeof reminderTime === 'string' ? new Date(reminderTime) : reminderTime;
    const now = new Date();
    const diffMs = reminderDate - now;
    
    if (diffMs <= 0) {
      return { isOverdue: true };
    }
    
    const diffSecs = Math.floor(diffMs / 1000);
    const days = Math.floor(diffSecs / 86400);
    const hours = Math.floor((diffSecs % 86400) / 3600);
    const mins = Math.floor(((diffSecs % 86400) % 3600) / 60);
    const secs = ((diffSecs % 86400) % 3600) % 60;
    
    return {
      isOverdue: false,
      days,
      hours,
      mins,
      secs,
      totalMinutes: Math.floor(diffMs / 60000)
    };
  }

  /**
   * Format time remaining for display
   * @param {Date|string} reminderTime - The time of the reminder
   * @returns {string} Formatted time remaining string
   */
  formatTimeRemaining(reminderTime) {
    const timeRemaining = this.getTimeRemaining(reminderTime);
    
    if (timeRemaining.isOverdue) {
      return 'Overdue';
    }
    
    if (timeRemaining.totalMinutes < 1) {
      return 'Less than a minute';
    } else if (timeRemaining.totalMinutes < 60) {
      return `${timeRemaining.mins} minute${timeRemaining.mins !== 1 ? 's' : ''}`;
    } else if (timeRemaining.totalMinutes < 1440) { // Less than a day
      return `${timeRemaining.hours} hour${timeRemaining.hours !== 1 ? 's' : ''}, ${timeRemaining.mins} minute${timeRemaining.mins !== 1 ? 's' : ''}`;
    } else {
      return `${timeRemaining.days} day${timeRemaining.days !== 1 ? 's' : ''}, ${timeRemaining.hours} hour${timeRemaining.hours !== 1 ? 's' : ''}`;
    }
  }
}

// Export a singleton instance
export default new ReminderService();
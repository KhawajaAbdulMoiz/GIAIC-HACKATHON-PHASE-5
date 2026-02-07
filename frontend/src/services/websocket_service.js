// Frontend service for handling WebSocket connections and real-time sync
class WebSocketService {
  constructor() {
    this.ws = null;
    this.reconnectAttempts = 0;
    this.maxReconnectAttempts = 5;
    this.reconnectInterval = 5000; // 5 seconds
    this.eventHandlers = {};
    this.isConnected = false;
    this.userId = null;
  }

  // Connect to WebSocket server
  connect(userId) {
    if (typeof window === 'undefined') {
      // Server-side rendering, skip WebSocket connection
      return;
    }
    
    this.userId = userId;
    
    // In a real implementation, this would connect to the actual WebSocket endpoint
    // For now, we'll simulate the connection
    console.log(`Connecting to WebSocket for user: ${userId}`);
    
    // In a real implementation:
    // const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    // const wsUrl = `${protocol}//${window.location.host}/ws/${userId}`;
    // this.ws = new WebSocket(wsUrl);
    //
    // this.ws.onopen = () => {
    //   this.isConnected = true;
    //   this.reconnectAttempts = 0;
    //   if (this.eventHandlers.onConnect) {
    //     this.eventHandlers.onConnect();
    //   }
    // };
    //
    // this.ws.onmessage = (event) => {
    //   const data = JSON.parse(event.data);
    //   this.handleMessage(data);
    // };
    //
    // this.ws.onclose = () => {
    //   this.isConnected = false;
    //   if (this.eventHandlers.onDisconnect) {
    //     this.eventHandlers.onDisconnect();
    //   }
    //   this.attemptReconnect(userId);
    // };
    //
    // this.ws.onerror = (error) => {
    //   console.error('WebSocket error:', error);
    //   if (this.eventHandlers.onError) {
    //     this.eventHandlers.onError(error);
    //   }
    // };
  }

  // Attempt to reconnect to WebSocket server
  attemptReconnect(userId) {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      console.log(`Attempting to reconnect (${this.reconnectAttempts}/${this.maxReconnectAttempts})...`);
      
      setTimeout(() => {
        this.connect(userId);
      }, this.reconnectInterval);
    } else {
      console.error('Max reconnection attempts reached');
      if (this.eventHandlers.onMaxReconnect) {
        this.eventHandlers.onMaxReconnect();
      }
    }
  }

  // Handle incoming messages
  handleMessage(data) {
    switch (data.type) {
      case 'task_update':
        if (this.eventHandlers.onTaskUpdate) {
          this.eventHandlers.onTaskUpdate(data.task, data.operation);
        }
        break;
      case 'reminder_notification':
        if (this.eventHandlers.onReminderNotification) {
          this.eventHandlers.onReminderNotification(data.reminder);
        }
        break;
      case 'system_message':
        if (this.eventHandlers.onSystemMessage) {
          this.eventHandlers.onSystemMessage(data.message);
        }
        break;
      default:
        console.warn('Unknown message type:', data.type);
    }
  }

  // Send a message to the WebSocket server
  sendMessage(message) {
    if (this.isConnected && this.ws) {
      this.ws.send(JSON.stringify(message));
    } else {
      console.warn('WebSocket is not connected');
    }
  }

  // Subscribe to connection events
  onConnect(callback) {
    this.eventHandlers.onConnect = callback;
  }

  onDisconnect(callback) {
    this.eventHandlers.onDisconnect = callback;
  }

  onError(callback) {
    this.eventHandlers.onError = callback;
  }

  onMaxReconnect(callback) {
    this.eventHandlers.onMaxReconnect = callback;
  }

  // Subscribe to specific data events
  onTaskUpdate(callback) {
    this.eventHandlers.onTaskUpdate = callback;
  }

  onReminderNotification(callback) {
    this.eventHandlers.onReminderNotification = callback;
  }

  onSystemMessage(callback) {
    this.eventHandlers.onSystemMessage = callback;
  }

  // Close the WebSocket connection
  disconnect() {
    if (this.ws) {
      this.ws.close();
      this.isConnected = false;
    }
  }
}

// Export singleton instance
export default new WebSocketService();
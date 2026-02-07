import asyncio
import json
from typing import Dict, List
from datetime import datetime
from fastapi import WebSocket, WebSocketDisconnect
import uuid


class ConnectionManager:
    """
    Manages WebSocket connections
    """
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, user_id: str):
        """
        Connect a new WebSocket connection for a user
        """
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

    def disconnect(self, websocket: WebSocket, user_id: str):
        """
        Disconnect a WebSocket connection for a user
        """
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            # If user has no more connections, remove from the dict
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_personal_message(self, message: str, websocket: WebSocket):
        """
        Send a message to a specific WebSocket connection
        """
        await websocket.send_text(message)

    async def broadcast_to_user(self, message: str, user_id: str):
        """
        Broadcast a message to all WebSocket connections for a specific user
        """
        if user_id in self.active_connections:
            disconnected_connections = []
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_text(message)
                except WebSocketDisconnect:
                    # Mark this connection for disconnection
                    disconnected_connections.append(connection)
            
            # Remove disconnected connections
            for connection in disconnected_connections:
                self.disconnect(connection, user_id)

    async def broadcast_to_all(self, message: str):
        """
        Broadcast a message to all connected clients
        """
        for user_id in self.active_connections:
            await self.broadcast_to_user(message, user_id)


# Global connection manager instance
manager = ConnectionManager()


class WebSocketService:
    """
    Service for handling WebSocket connections and real-time synchronization
    """
    
    def __init__(self):
        self.manager = manager

    async def handle_websocket_connection(self, websocket: WebSocket, user_id: str):
        """
        Handle a new WebSocket connection from a user
        """
        await self.manager.connect(websocket, user_id)
        try:
            while True:
                # Listen for messages from the client (if needed)
                data = await websocket.receive_text()
                # Process any client messages if needed
                message_data = json.loads(data)
                
                # Echo back for now
                response = {
                    "message": "Received your message",
                    "timestamp": datetime.utcnow().isoformat(),
                    "data": message_data
                }
                await self.manager.send_personal_message(json.dumps(response), websocket)
        except WebSocketDisconnect:
            self.manager.disconnect(websocket, user_id)

    async def broadcast_task_update(self, user_id: str, task_data: Dict, operation: str):
        """
        Broadcast a task update to all connected clients for a user
        """
        message = {
            "type": "task_update",
            "operation": operation,
            "task": task_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await self.manager.broadcast_to_user(json.dumps(message), user_id)

    async def broadcast_reminder_notification(self, user_id: str, reminder_data: Dict):
        """
        Broadcast a reminder notification to all connected clients for a user
        """
        message = {
            "type": "reminder_notification",
            "reminder": reminder_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await self.manager.broadcast_to_user(json.dumps(message), user_id)

    async def broadcast_system_message(self, user_id: str, message_text: str):
        """
        Broadcast a system message to all connected clients for a user
        """
        message = {
            "type": "system_message",
            "message": message_text,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        await self.manager.broadcast_to_user(json.dumps(message), user_id)

    async def handle_task_event_for_sync(self, event_data: dict):
        """
        Handle task events and broadcast them for real-time synchronization
        """
        try:
            event_type = event_data.get("event_type")
            task_id = event_data.get("task_id")
            user_id = event_data.get("user_id")
            payload = event_data.get("payload", {})
            
            # Determine the operation type based on the event type
            operation_map = {
                "task_created": "create",
                "task_updated": "update",
                "task_completed": "complete",
                "task_deleted": "delete"
            }
            
            operation = operation_map.get(event_type, "unknown")
            
            if operation != "unknown":
                # Prepare the task data for broadcasting
                task_sync_data = {
                    "id": task_id,
                    "operation": operation,
                    "payload": payload,
                    "timestamp": event_data.get("timestamp", datetime.utcnow().isoformat())
                }
                
                # Broadcast to all connected clients for the user
                await self.broadcast_task_update(user_id, task_sync_data, operation)
                
                return True
            else:
                print(f"Unknown task event type for sync: {event_type}")
                return False
                
        except Exception as e:
            print(f"Error handling task event for sync: {str(e)}")
            return False

    async def handle_reminder_event_for_sync(self, event_data: dict):
        """
        Handle reminder events and broadcast them to relevant users
        """
        try:
            event_type = event_data.get("event_type")
            task_id = event_data.get("task_id")
            user_id = event_data.get("user_id")
            payload = event_data.get("payload", {})
            
            if event_type == "reminder_triggered":
                # Prepare the reminder data for broadcasting
                reminder_sync_data = {
                    "task_id": task_id,
                    "user_id": user_id,
                    "payload": payload,
                    "timestamp": event_data.get("timestamp", datetime.utcnow().isoformat())
                }
                
                # Broadcast to all connected clients for the user
                await self.broadcast_reminder_notification(user_id, reminder_sync_data)
                
                return True
            else:
                print(f"Unknown reminder event type for sync: {event_type}")
                return False
                
        except Exception as e:
            print(f"Error handling reminder event for sync: {str(e)}")
            return False


# Global WebSocket service instance
websocket_service = WebSocketService()
from sqlmodel import Session, select
from datetime import datetime
from typing import Optional, List
import uuid
import json
from models.event_model import EventLog, EventLogCreate
from dapr_integration.client import dapr_client


class EventService:
    def __init__(self, session: Session):
        self.session = session

    def create_event_log(self, event_type: str, user_id: str, task_id: Optional[str] = None, 
                         payload: Optional[dict] = None, correlation_id: Optional[str] = None) -> Optional[EventLog]:
        """
        Create an event log entry
        """
        try:
            # Create the event log
            event_create = EventLogCreate(
                event_type=event_type,
                user_id=uuid.UUID(user_id),
                task_id=uuid.UUID(task_id) if task_id else None,
                payload=json.dumps(payload) if payload else None,
                correlation_id=uuid.UUID(correlation_id) if correlation_id else uuid.uuid4()
            )
            
            event = EventLog.model_validate(event_create)
            event.timestamp = datetime.utcnow()
            
            # Add to database
            self.session.add(event)
            self.session.commit()
            self.session.refresh(event)
            
            return event
        except Exception as e:
            print(f"Error creating event log: {str(e)}")
            return None

    def get_event_by_id(self, event_id: str, user_id: str) -> Optional[EventLog]:
        """
        Get a specific event by ID for a specific user
        """
        event_uuid = uuid.UUID(event_id)
        event = self.session.get(EventLog, event_uuid)
        
        if event and str(event.user_id) == user_id:
            return event
        return None

    def get_events_for_task(self, task_id: str, user_id: str) -> List[EventLog]:
        """
        Get all events for a specific task
        """
        task_uuid = uuid.UUID(task_id)
        
        query = select(EventLog).where(
            EventLog.task_id == task_uuid,
            EventLog.user_id == uuid.UUID(user_id)
        ).order_by(EventLog.timestamp.desc())
        
        events = self.session.exec(query).all()
        return events

    def get_events_for_user(self, user_id: str, event_types: Optional[List[str]] = None, 
                           limit: int = 100, offset: int = 0) -> List[EventLog]:
        """
        Get events for a specific user, optionally filtered by event type
        """
        query = select(EventLog).where(EventLog.user_id == uuid.UUID(user_id))
        
        if event_types:
            query = query.where(EventLog.event_type.in_(event_types))
        
        query = query.order_by(EventLog.timestamp.desc()).offset(offset).limit(limit)
        
        events = self.session.exec(query).all()
        return events

    async def publish_task_event(self, event_type: str, task_id: str, user_id: str, payload: dict) -> bool:
        """
        Publish a task-related event via Dapr pub/sub
        """
        try:
            event_data = {
                "event_type": event_type,
                "task_id": task_id,
                "user_id": user_id,
                "timestamp": datetime.utcnow().isoformat(),
                "payload": payload
            }
            
            # Publish to the task-events topic
            success = await dapr_client.publish_event("pubsub", "task-events", event_data)
            
            # Also log the event in the database
            self.create_event_log(event_type, user_id, task_id, payload)
            
            return success
        except Exception as e:
            print(f"Error publishing task event: {str(e)}")
            return False

    async def publish_reminder_event(self, task_id: str, user_id: str, reminder_time: str, task_details: dict) -> bool:
        """
        Publish a reminder event via Dapr pub/sub
        """
        try:
            event_data = {
                "task_id": task_id,
                "user_id": user_id,
                "reminder_time": reminder_time,
                "task_details": task_details,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Publish to the reminders topic
            success = await dapr_client.publish_event("pubsub", "reminders", event_data)
            
            # Also log the event in the database
            payload = {
                "reminder_time": reminder_time,
                "task_details": task_details
            }
            self.create_event_log("reminder_scheduled", user_id, task_id, payload)
            
            return success
        except Exception as e:
            print(f"Error publishing reminder event: {str(e)}")
            return False

    async def publish_sync_event(self, task_id: str, user_id: str, operation: str, updated_fields: dict) -> bool:
        """
        Publish a real-time sync event via Dapr pub/sub
        """
        try:
            event_data = {
                "task_id": task_id,
                "user_id": user_id,
                "operation": operation,
                "updated_fields": updated_fields,
                "timestamp": datetime.utcnow().isoformat()
            }
            
            # Publish to the task-updates topic
            success = await dapr_client.publish_event("pubsub", "task-updates", event_data)
            
            # Also log the event in the database
            payload = {
                "operation": operation,
                "updated_fields": updated_fields
            }
            self.create_event_log(f"sync_{operation}", user_id, task_id, payload)
            
            return success
        except Exception as e:
            print(f"Error publishing sync event: {str(e)}")
            return False

    def get_events_by_type(self, user_id: str, event_type: str, limit: int = 50) -> List[EventLog]:
        """
        Get events of a specific type for a user
        """
        query = select(EventLog).where(
            EventLog.user_id == uuid.UUID(user_id),
            EventLog.event_type == event_type
        ).order_by(EventLog.timestamp.desc()).limit(limit)
        
        events = self.session.exec(query).all()
        return events

    def get_recent_events(self, user_id: str, hours: int = 24) -> List[EventLog]:
        """
        Get events for a user from the last specified hours
        """
        from datetime import timedelta
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        query = select(EventLog).where(
            EventLog.user_id == uuid.UUID(user_id),
            EventLog.timestamp >= cutoff_time
        ).order_by(EventLog.timestamp.desc())
        
        events = self.session.exec(query).all()
        return events

    def handle_sync_event(self, event_data: dict) -> bool:
        """
        Handle real-time sync events received from the event stream
        """
        try:
            event_type = event_data.get("event_type")
            task_id = event_data.get("task_id")
            user_id = event_data.get("user_id")
            operation = event_data.get("operation")
            updated_fields = event_data.get("updated_fields", {})
            
            if event_type == "sync_task_updated" or "task-updates" in str(event_data):
                # Handle the event when a task is updated and needs to be synced
                print(f"Sync event: Task {task_id} was {operation} for user {user_id}")
                
                # Log the event
                self.create_event_log(
                    "sync_task_updated",
                    user_id,
                    task_id,
                    {
                        "operation": operation,
                        "updated_fields": updated_fields
                    }
                )
                
                # In a real implementation, we would broadcast this update to all connected clients
                # This would typically be done via WebSocket connections
                return True
            elif event_type == "sync_task_created":
                # Handle the event when a task is created and needs to be synced
                print(f"Sync event: Task {task_id} was created for user {user_id}")
                
                # Log the event
                self.create_event_log(
                    "sync_task_created",
                    user_id,
                    task_id,
                    {
                        "operation": "create"
                    }
                )
                
                return True
            elif event_type == "sync_task_deleted":
                # Handle the event when a task is deleted and needs to be synced
                print(f"Sync event: Task {task_id} was deleted for user {user_id}")
                
                # Log the event
                self.create_event_log(
                    "sync_task_deleted",
                    user_id,
                    task_id,
                    {
                        "operation": "delete"
                    }
                )
                
                return True
            elif event_type == "sync_task_completed":
                # Handle the event when a task is completed and needs to be synced
                print(f"Sync event: Task {task_id} was completed for user {user_id}")
                
                # Log the event
                self.create_event_log(
                    "sync_task_completed",
                    user_id,
                    task_id,
                    {
                        "operation": "complete"
                    }
                )
                
                return True
            else:
                print(f"Unknown sync event type: {event_type}")
                return False
                
        except Exception as e:
            print(f"Error handling sync event: {str(e)}")
            return False

    def log_task_event(self, event_type: str, task_id: str, user_id: str, payload: Optional[dict] = None) -> bool:
        """
        Log a task-related event to the audit trail
        """
        try:
            event = self.create_event_log(event_type, user_id, task_id, payload)
            return event is not None
        except Exception as e:
            print(f"Error logging task event: {str(e)}")
            return False

    def log_user_action(self, action: str, user_id: str, details: Optional[dict] = None) -> bool:
        """
        Log a user action to the audit trail
        """
        try:
            payload = {
                "action": action,
                "details": details
            }
            event = self.create_event_log("user_action", user_id, None, payload)
            return event is not None
        except Exception as e:
            print(f"Error logging user action: {str(e)}")
            return False

    def log_system_event(self, event_type: str, user_id: Optional[str] = None, 
                         task_id: Optional[str] = None, details: Optional[dict] = None) -> bool:
        """
        Log a system event to the audit trail
        """
        try:
            payload = {
                "event_type": event_type,
                "details": details
            }
            event = self.create_event_log(f"system_{event_type}", user_id, task_id, payload)
            return event is not None
        except Exception as e:
            print(f"Error logging system event: {str(e)}")
            return False

    def get_audit_trail(self, user_id: str, limit: int = 100, offset: int = 0) -> List[EventLog]:
        """
        Retrieve audit trail for a specific user
        """
        try:
            return self.get_events_for_user(user_id, limit=limit, offset=offset)
        except Exception as e:
            print(f"Error retrieving audit trail: {str(e)}")
            return []
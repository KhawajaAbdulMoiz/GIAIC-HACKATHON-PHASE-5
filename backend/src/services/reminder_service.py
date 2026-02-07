from sqlmodel import Session, select
from datetime import datetime, timedelta
from typing import Optional
import uuid
from models.reminder_model import Reminder, ReminderCreate, ReminderUpdate
from models.task_model import Task
from dapr_integration.client import dapr_client
import asyncio


class ReminderService:
    def __init__(self, session: Session):
        self.session = session

    def schedule_reminder(self, task_id: str, user_id: str, scheduled_time: datetime, reminder_type: str = "custom") -> Optional[Reminder]:
        """
        Schedule a reminder for a task
        """
        # Verify that the task belongs to the user
        task_uuid = uuid.UUID(task_id)
        task = self.session.get(Task, task_uuid)
        
        if not task or str(task.user_id) != user_id:
            return None
        
        # Create reminder data
        reminder_create = ReminderCreate(
            task_id=task_uuid,
            user_id=uuid.UUID(user_id),
            scheduled_time=scheduled_time
        )
        
        # Create the reminder
        reminder = Reminder.model_validate(reminder_create)
        reminder.created_at = datetime.utcnow()
        
        # Add to database
        self.session.add(reminder)
        self.session.commit()
        self.session.refresh(reminder)
        
        # Publish reminder event
        self._publish_reminder_event(str(reminder.id), task_id, user_id, scheduled_time, {
            "reminder_type": reminder_type,
            "task_title": task.title
        })
        
        return reminder

    def get_reminder(self, reminder_id: str, user_id: str) -> Optional[Reminder]:
        """
        Get a specific reminder by ID for a specific user
        """
        reminder_uuid = uuid.UUID(reminder_id)
        reminder = self.session.get(Reminder, reminder_uuid)
        
        if reminder and str(reminder.user_id) == user_id:
            return reminder
        return None

    def get_task_reminder(self, task_id: str, user_id: str) -> Optional[Reminder]:
        """
        Get the reminder for a specific task for a specific user
        """
        task_uuid = uuid.UUID(task_id)
        
        query = select(Reminder).where(
            Reminder.task_id == task_uuid,
            Reminder.user_id == uuid.UUID(user_id)
        )
        
        reminder = self.session.exec(query).first()
        return reminder

    def update_reminder(self, reminder_id: str, reminder_update: ReminderUpdate, user_id: str) -> Optional[Reminder]:
        """
        Update a reminder
        """
        reminder = self.get_reminder(reminder_id, user_id)
        if not reminder:
            return None
        
        # Update fields
        update_data = reminder_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(reminder, field, value)
        
        reminder.updated_at = datetime.utcnow()
        
        # Update the database
        self.session.add(reminder)
        self.session.commit()
        self.session.refresh(reminder)
        
        return reminder

    def delete_reminder(self, reminder_id: str, user_id: str) -> bool:
        """
        Delete a reminder
        """
        reminder = self.get_reminder(reminder_id, user_id)
        if not reminder:
            return False
        
        self.session.delete(reminder)
        self.session.commit()
        
        return True

    def process_scheduled_reminders(self):
        """
        Process all scheduled reminders that are due
        This would typically be called by a scheduler/cron job
        """
        # Get all reminders that are scheduled for the past and not yet sent
        query = select(Reminder).where(
            Reminder.scheduled_time <= datetime.utcnow(),
            Reminder.status == "scheduled"
        )
        
        due_reminders = self.session.exec(query).all()
        
        for reminder in due_reminders:
            # Update the reminder status to 'sent'
            reminder.status = "sent"
            reminder.sent_at = datetime.utcnow()
            
            # Update the database
            self.session.add(reminder)
            self.session.commit()
            
            # Trigger the actual notification delivery
            self._trigger_notification(reminder)

    def _trigger_notification(self, reminder: Reminder):
        """
        Trigger the actual notification delivery
        This would integrate with a notification service (email, push, SMS, etc.)
        """
        # For now, we'll just publish an event via Dapr
        # In a real implementation, this would call an actual notification service
        task = self.session.get(Task, reminder.task_id)
        
        notification_payload = {
            "reminder_id": str(reminder.id),
            "task_id": str(reminder.task_id),
            "user_id": str(reminder.user_id),
            "task_title": task.title if task else "Unknown Task",
            "scheduled_time": reminder.scheduled_time.isoformat(),
            "sent_time": reminder.sent_at.isoformat() if reminder.sent_at else None
        }
        
        # Publish notification event
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(
            dapr_client.publish_event("pubsub", "reminders", {
                "event_type": "reminder_triggered",
                "timestamp": datetime.utcnow().isoformat(),
                "payload": notification_payload
            })
        )
        loop.close()

    def _publish_reminder_event(self, reminder_id: str, task_id: str, user_id: str, scheduled_time: datetime, details: dict):
        """
        Publish a reminder event via Dapr
        """
        event_data = {
            "event_type": "reminder_scheduled",
            "reminder_id": reminder_id,
            "task_id": task_id,
            "user_id": user_id,
            "scheduled_time": scheduled_time.isoformat(),
            "timestamp": datetime.utcnow().isoformat(),
            "details": details
        }
        
        # Publish the event asynchronously
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(
            dapr_client.publish_event("pubsub", "reminders", event_data)
        )
        loop.close()

    def create_task_reminder_from_task(self, task: Task) -> Optional[Reminder]:
        """
        Create a reminder based on a task's reminder_time
        """
        if not task.reminder_time:
            return None
        
        # Check if a reminder already exists for this task
        existing_reminder = self.get_task_reminder(str(task.id), str(task.user_id))
        if existing_reminder:
            # Update the existing reminder with the new time
            reminder_update = ReminderUpdate(scheduled_time=task.reminder_time)
            return self.update_reminder(str(existing_reminder.id), reminder_update, str(task.user_id))
        
        # Create a new reminder
        return self.schedule_reminder(
            str(task.id), 
            str(task.user_id), 
            task.reminder_time, 
            "task_reminder"
        )

    def handle_reminder_event(self, event_data: dict) -> bool:
        """
        Handle reminder events received from the event stream
        """
        try:
            event_type = event_data.get("event_type")
            task_id = event_data.get("task_id")
            user_id = event_data.get("user_id")
            payload = event_data.get("payload", {})
            
            if event_type == "reminder_triggered":
                # Handle the event when a reminder is triggered
                reminder_id = payload.get("reminder_id")
                task_title = payload.get("task_title", "Unknown Task")
                
                print(f"Reminder triggered for task: {task_title} (ID: {task_id})")
                
                # In a real implementation, we would send the actual notification to the user
                # This could be via email, push notification, SMS, etc.
                
                # Update the reminder status to 'delivered'
                if reminder_id:
                    reminder_update = ReminderUpdate(status="delivered", sent_at=datetime.utcnow())
                    self.update_reminder(reminder_id, reminder_update, user_id)
                
                return True
            elif event_type == "reminder_scheduled":
                # Handle the event when a reminder is scheduled
                scheduled_time = payload.get("scheduled_time")
                print(f"Reminder scheduled for task {task_id} at {scheduled_time}")
                return True
            else:
                print(f"Unknown event type for reminder service: {event_type}")
                return False
                
        except Exception as e:
            print(f"Error handling reminder event: {str(e)}")
            return False
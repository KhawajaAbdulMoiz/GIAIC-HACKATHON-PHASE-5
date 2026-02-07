from typing import Dict, Any
from datetime import datetime
import json
import uuid


class ReminderTools:
    """
    Tools for the reminder agent to interact with the system
    """
    
    def __init__(self, db_session, task_service, reminder_service):
        self.db_session = db_session
        self.task_service = task_service
        self.reminder_service = reminder_service

    def schedule_reminder_tool(self, user_id: str, task_id: str, reminder_time: str, reminder_type: str = "custom") -> Dict[str, Any]:
        """
        Tool to schedule a reminder for a specific task
        """
        try:
            # Verify that the task belongs to the user
            task = self.task_service.get_task(task_id, user_id)
            if not task:
                return {
                    "status": "error",
                    "message": "Task not found or does not belong to user"
                }
            
            # Parse the reminder time
            from datetime import datetime
            parsed_reminder_time = datetime.fromisoformat(reminder_time)
            
            # Schedule the reminder using the reminder service
            reminder = self.reminder_service.schedule_reminder(
                task_id,
                user_id,
                parsed_reminder_time,
                reminder_type
            )
            
            if not reminder:
                return {
                    "status": "error",
                    "message": "Failed to schedule reminder"
                }
            
            return {
                "status": "success",
                "message": "Reminder scheduled successfully",
                "reminder_id": str(reminder.id),
                "task_id": task_id,
                "scheduled_time": reminder.scheduled_time.isoformat(),
                "reminder_type": reminder_type
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to schedule reminder: {str(e)}"
            }

    def get_reminder_info_tool(self, reminder_id: str, user_id: str) -> Dict[str, Any]:
        """
        Tool to get information about a specific reminder
        """
        try:
            # Get the reminder
            reminder = self.reminder_service.get_reminder(reminder_id, user_id)
            if not reminder:
                return {
                    "status": "error",
                    "message": "Reminder not found or does not belong to user"
                }
            
            # Get the associated task
            task = self.task_service.get_task(str(reminder.task_id), user_id)
            
            return {
                "status": "success",
                "reminder_id": str(reminder.id),
                "task_id": str(reminder.task_id),
                "task_title": task.title if task else "Unknown Task",
                "scheduled_time": reminder.scheduled_time.isoformat(),
                "status": reminder.status,
                "created_at": reminder.created_at.isoformat(),
                "sent_at": reminder.sent_at.isoformat() if reminder.sent_at else None
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get reminder info: {str(e)}"
            }

    def get_task_reminders_tool(self, task_id: str, user_id: str) -> Dict[str, Any]:
        """
        Tool to get all reminders for a specific task
        """
        try:
            # Verify that the task belongs to the user
            task = self.task_service.get_task(task_id, user_id)
            if not task:
                return {
                    "status": "error",
                    "message": "Task not found or does not belong to user"
                }
            
            # Get reminders for the task
            reminders = self.reminder_service.get_task_reminders(task_id, user_id)
            
            reminder_list = []
            for reminder in reminders:
                reminder_list.append({
                    "id": str(reminder.id),
                    "scheduled_time": reminder.scheduled_time.isoformat(),
                    "status": reminder.status,
                    "created_at": reminder.created_at.isoformat(),
                    "sent_at": reminder.sent_at.isoformat() if reminder.sent_at else None
                })
            
            return {
                "status": "success",
                "task_id": task_id,
                "reminders": reminder_list
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get task reminders: {str(e)}"
            }

    def update_reminder_tool(self, reminder_id: str, user_id: str, scheduled_time: str = None, reminder_type: str = None) -> Dict[str, Any]:
        """
        Tool to update an existing reminder
        """
        try:
            # Get the existing reminder
            existing_reminder = self.reminder_service.get_reminder(reminder_id, user_id)
            if not existing_reminder:
                return {
                    "status": "error",
                    "message": "Reminder not found or does not belong to user"
                }
            
            # Prepare update data
            update_data = {}
            if scheduled_time:
                from datetime import datetime
                update_data["scheduled_time"] = datetime.fromisoformat(scheduled_time)
            if reminder_type:
                update_data["type"] = reminder_type
            
            # Update the reminder
            from models.reminder_model import ReminderUpdate
            reminder_update = ReminderUpdate(**update_data)
            updated_reminder = self.reminder_service.update_reminder(reminder_id, reminder_update, user_id)
            
            if not updated_reminder:
                return {
                    "status": "error",
                    "message": "Failed to update reminder"
                }
            
            return {
                "status": "success",
                "message": "Reminder updated successfully",
                "reminder_id": str(updated_reminder.id),
                "scheduled_time": updated_reminder.scheduled_time.isoformat(),
                "status": updated_reminder.status
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to update reminder: {str(e)}"
            }

    def cancel_reminder_tool(self, reminder_id: str, user_id: str) -> Dict[str, Any]:
        """
        Tool to cancel (delete) an existing reminder
        """
        try:
            # Get the reminder to verify it belongs to the user
            existing_reminder = self.reminder_service.get_reminder(reminder_id, user_id)
            if not existing_reminder:
                return {
                    "status": "error",
                    "message": "Reminder not found or does not belong to user"
                }
            
            # Delete the reminder
            success = self.reminder_service.delete_reminder(reminder_id, user_id)
            
            if not success:
                return {
                    "status": "error",
                    "message": "Failed to cancel reminder"
                }
            
            return {
                "status": "success",
                "message": "Reminder cancelled successfully",
                "reminder_id": reminder_id
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to cancel reminder: {str(e)}"
            }

    def get_upcoming_reminders_tool(self, user_id: str, hours_ahead: int = 24) -> Dict[str, Any]:
        """
        Tool to get all upcoming reminders for a user within the specified time window
        """
        try:
            # Calculate the cutoff time
            from datetime import timedelta
            cutoff_time = datetime.utcnow() + timedelta(hours=hours_ahead)
            
            # Get upcoming reminders
            reminders = self.reminder_service.get_upcoming_reminders(user_id, cutoff_time)
            
            reminder_list = []
            for reminder in reminders:
                # Get the associated task
                task = self.task_service.get_task(str(reminder.task_id), user_id)
                
                reminder_list.append({
                    "id": str(reminder.id),
                    "task_id": str(reminder.task_id),
                    "task_title": task.title if task else "Unknown Task",
                    "scheduled_time": reminder.scheduled_time.isoformat(),
                    "status": reminder.status,
                    "created_at": reminder.created_at.isoformat()
                })
            
            return {
                "status": "success",
                "upcoming_reminders": reminder_list,
                "time_window_hours": hours_ahead
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get upcoming reminders: {str(e)}"
            }

    def get_user_reminders_summary_tool(self, user_id: str) -> Dict[str, Any]:
        """
        Tool to get a summary of all reminders for a user
        """
        try:
            # Get all reminders for the user
            all_reminders = self.reminder_service.get_user_reminders(user_id)
            
            # Categorize reminders by status
            status_counts = {"scheduled": 0, "sent": 0, "delivered": 0, "failed": 0}
            total_reminders = len(all_reminders)
            
            for reminder in all_reminders:
                status_counts[reminder.status] = status_counts.get(reminder.status, 0) + 1
            
            # Calculate upcoming reminders (next 24 hours)
            from datetime import timedelta
            cutoff_time = datetime.utcnow() + timedelta(hours=24)
            upcoming_reminders = [
                r for r in all_reminders 
                if r.scheduled_time <= cutoff_time and r.status == "scheduled"
            ]
            
            return {
                "status": "success",
                "summary": {
                    "total_reminders": total_reminders,
                    "status_breakdown": status_counts,
                    "upcoming_24h": len(upcoming_reminders)
                }
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get user reminders summary: {str(e)}"
            }

    def reschedule_reminder_tool(self, reminder_id: str, user_id: str, new_time: str) -> Dict[str, Any]:
        """
        Tool to reschedule an existing reminder to a new time
        """
        try:
            # Get the existing reminder
            existing_reminder = self.reminder_service.get_reminder(reminder_id, user_id)
            if not existing_reminder:
                return {
                    "status": "error",
                    "message": "Reminder not found or does not belong to user"
                }
            
            # Parse the new time
            from datetime import datetime
            new_reminder_time = datetime.fromisoformat(new_time)
            
            # Update the reminder with the new time
            from models.reminder_model import ReminderUpdate
            reminder_update = ReminderUpdate(scheduled_time=new_reminder_time)
            updated_reminder = self.reminder_service.update_reminder(reminder_id, reminder_update, user_id)
            
            if not updated_reminder:
                return {
                    "status": "error",
                    "message": "Failed to reschedule reminder"
                }
            
            return {
                "status": "success",
                "message": "Reminder rescheduled successfully",
                "reminder_id": str(updated_reminder.id),
                "new_scheduled_time": updated_reminder.scheduled_time.isoformat(),
                "previous_scheduled_time": existing_reminder.scheduled_time.isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to reschedule reminder: {str(e)}"
            }
from typing import Dict, Any, List
from datetime import datetime
import json
import uuid


class RecurringTaskTools:
    """
    Tools for the recurring task agent to interact with the system
    """
    
    def __init__(self, db_session, task_service, recurring_task_service):
        self.db_session = db_session
        self.task_service = task_service
        self.recurring_task_service = recurring_task_service

    def create_recurring_task_tool(self, user_id: str, title: str, description: str = "", 
                                   priority: str = "medium", due_date: str = None, 
                                   reminder_time: str = None, recurrence_rule: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Tool to create a recurring task
        """
        try:
            # Validate required parameters
            if not title:
                return {
                    "status": "error",
                    "message": "Title is required for creating a task"
                }
            
            if not recurrence_rule:
                return {
                    "status": "error",
                    "message": "Recurrence rule is required for recurring tasks"
                }
            
            # Validate recurrence rule structure
            required_fields = ["frequency", "interval"]
            for field in required_fields:
                if field not in recurrence_rule:
                    return {
                        "status": "error",
                        "message": f"Missing required field in recurrence rule: {field}"
                    }
            
            # Prepare task data
            task_data = {
                "title": title,
                "description": description,
                "priority": priority,
                "status": "pending"
            }
            
            if due_date:
                from datetime import datetime
                task_data["due_date"] = datetime.fromisoformat(due_date)
            
            if reminder_time:
                task_data["reminder_time"] = datetime.fromisoformat(reminder_time)
            
            if recurrence_rule:
                task_data["recurrence_rule"] = json.dumps(recurrence_rule)
            
            # Create the task using the task service
            from models.task_model import TaskCreate
            task_create = TaskCreate(**task_data)
            task = self.task_service.create_task(task_create, user_id)
            
            # If the task has a reminder time, schedule a reminder
            if reminder_time:
                from services.reminder_service import ReminderService
                reminder_service = ReminderService(self.db_session)
                reminder_service.schedule_reminder(
                    str(task.id),
                    user_id,
                    task_data["reminder_time"]
                )
            
            return {
                "status": "success",
                "message": "Recurring task created successfully",
                "task_id": str(task.id),
                "title": task.title,
                "next_occurrence_date": self._calculate_next_occurrence_date(task)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to create recurring task: {str(e)}"
            }

    def get_recurring_task_info_tool(self, task_id: str, user_id: str) -> Dict[str, Any]:
        """
        Tool to get information about a recurring task
        """
        try:
            # Get the task
            task = self.task_service.get_task(task_id, user_id)
            if not task or not task.recurrence_rule:
                return {
                    "status": "error",
                    "message": "Task not found or not a recurring task"
                }
            
            # Parse the recurrence rule
            recurrence_rule = json.loads(task.recurrence_rule)
            
            return {
                "status": "success",
                "task_id": task_id,
                "title": task.title,
                "description": task.description,
                "status": task.status,
                "priority": task.priority,
                "due_date": task.due_date.isoformat() if task.due_date else None,
                "recurrence_rule": recurrence_rule,
                "next_occurrence_date": self._calculate_next_occurrence_date(task),
                "created_at": task.created_at.isoformat(),
                "updated_at": task.updated_at.isoformat()
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get recurring task info: {str(e)}"
            }

    def update_recurring_task_tool(self, task_id: str, user_id: str, **updates) -> Dict[str, Any]:
        """
        Tool to update a recurring task
        """
        try:
            # Get the existing task
            existing_task = self.task_service.get_task(task_id, user_id)
            if not existing_task:
                return {
                    "status": "error",
                    "message": "Task not found"
                }
            
            # Prepare update data
            from models.task_model import TaskUpdate
            task_update = TaskUpdate(**{k: v for k, v in updates.items() if hasattr(TaskUpdate, k)})
            
            # Update the task
            updated_task = self.task_service.update_task(task_id, task_update, user_id)
            
            return {
                "status": "success",
                "message": "Recurring task updated successfully",
                "task_id": str(updated_task.id)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to update recurring task: {str(e)}"
            }

    def cancel_recurring_task_tool(self, task_id: str, user_id: str) -> Dict[str, Any]:
        """
        Tool to cancel a recurring task (prevent future occurrences)
        """
        try:
            # Get the task
            task = self.task_service.get_task(task_id, user_id)
            if not task:
                return {
                    "status": "error",
                    "message": "Task not found"
                }
            
            # To cancel a recurring task, we update its recurrence rule to end after this occurrence
            recurrence_rule = json.loads(task.recurrence_rule) if task.recurrence_rule else {}
            
            # Modify the end condition to end after the current occurrence
            recurrence_rule['end_condition'] = {
                'type': 'after_occurrences',
                'count': self._count_total_occurrences(task)  # End after current count
            }
            
            from models.task_model import TaskUpdate
            task_update = TaskUpdate(
                recurrence_rule=json.dumps(recurrence_rule)
            )
            
            # Update the task
            updated_task = self.task_service.update_task(task_id, task_update, user_id)
            
            return {
                "status": "success",
                "message": "Recurring task cancelled successfully",
                "task_id": str(updated_task.id)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to cancel recurring task: {str(e)}"
            }

    def get_recurring_tasks_summary_tool(self, user_id: str) -> Dict[str, Any]:
        """
        Tool to get a summary of all recurring tasks for a user
        """
        try:
            # Get all tasks for the user
            all_tasks = self.task_service.get_tasks(user_id, filters={})
            
            # Filter for recurring tasks
            recurring_tasks = [task for task in all_tasks if task.recurrence_rule]
            
            # Prepare summary data
            summary = {
                "total_recurring_tasks": len(recurring_tasks),
                "tasks": []
            }
            
            for task in recurring_tasks:
                recurrence_rule = json.loads(task.recurrence_rule) if task.recurrence_rule else {}
                task_summary = {
                    "id": str(task.id),
                    "title": task.title,
                    "frequency": recurrence_rule.get("frequency", "unknown"),
                    "status": task.status,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "next_occurrence_date": self._calculate_next_occurrence_date(task)
                }
                summary["tasks"].append(task_summary)
            
            return {
                "status": "success",
                "summary": summary
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get recurring tasks summary: {str(e)}"
            }

    def _calculate_next_occurrence_date(self, task) -> str:
        """
        Calculate the next occurrence date based on the recurrence rule
        """
        if not task.recurrence_rule or not task.due_date:
            return "No recurrence rule or due date"
        
        try:
            import calendar
            from datetime import timedelta
            
            recurrence_rule = json.loads(task.recurrence_rule)
            current_due_date = task.due_date
            
            if recurrence_rule['frequency'] == "daily":
                next_date = current_due_date + timedelta(days=recurrence_rule['interval'])
            elif recurrence_rule['frequency'] == "weekly":
                next_date = current_due_date + timedelta(weeks=recurrence_rule['interval'])
            elif recurrence_rule['frequency'] == "monthly":
                # Calculate next month, handling month overflow
                year = current_due_date.year
                month = current_due_date.month + recurrence_rule['interval']
                
                while month > 12:
                    year += 1
                    month -= 12
                
                # Handle day overflow (e.g., Jan 31 + 1 month should be Feb 28/29, not Mar 3)
                day = min(current_due_date.day, calendar.monthrange(year, month)[1])
                
                next_date = current_due_date.replace(year=year, month=month, day=day)
            elif recurrence_rule['frequency'] == "yearly":
                next_date = current_due_date.replace(year=current_due_date.year + recurrence_rule['interval'])
            else:
                return "Invalid frequency"
            
            return next_date.isoformat()
        except Exception as e:
            return f"Error calculating next occurrence: {str(e)}"

    def _count_total_occurrences(self, task) -> int:
        """
        Count total occurrences of a recurring task
        """
        # This would typically query the database for all tasks with the same parent_task_id
        # For now, we'll return a placeholder value
        # In a real implementation, this would count all tasks where parent_task_id == task.id
        return 1
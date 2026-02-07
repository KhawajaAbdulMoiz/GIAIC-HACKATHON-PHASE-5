from typing import Dict, Any, List
from datetime import datetime
import json
import uuid


class RecurringTaskAgent:
    """
    Agent responsible for handling recurring task operations
    """
    
    def __init__(self, db_session, task_service, recurring_task_service):
        self.db_session = db_session
        self.task_service = task_service
        self.recurring_task_service = recurring_task_service

    async def create_recurring_task(self, user_id: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a recurring task based on user request
        """
        try:
            # Validate recurrence rule
            recurrence_rule = task_data.get('recurrence_rule')
            if not recurrence_rule:
                return {
                    "status": "error",
                    "message": "Recurrence rule is required for recurring tasks"
                }
            
            # Validate the recurrence rule structure
            required_fields = ["frequency", "interval"]
            for field in required_fields:
                if field not in recurrence_rule:
                    return {
                        "status": "error",
                        "message": f"Missing required field in recurrence rule: {field}"
                    }
            
            # Create the task using the task service
            from models.task_model import TaskCreate
            task_create = TaskCreate(**{k: v for k, v in task_data.items() if hasattr(TaskCreate, k)})
            task = self.task_service.create_task(task_create, user_id)
            
            return {
                "status": "success",
                "message": "Recurring task created successfully",
                "task_id": str(task.id),
                "next_occurrence_date": self._calculate_next_occurrence_date(task)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to create recurring task: {str(e)}"
            }

    async def get_recurring_task_info(self, task_id: str, user_id: str) -> Dict[str, Any]:
        """
        Get information about a recurring task
        """
        try:
            task = self.task_service.get_task(task_id, user_id)
            if not task or not task.recurrence_rule:
                return {
                    "status": "error",
                    "message": "Task not found or not a recurring task"
                }
            
            recurrence_rule = json.loads(task.recurrence_rule)
            
            return {
                "status": "success",
                "task_id": task_id,
                "title": task.title,
                "recurrence_rule": recurrence_rule,
                "next_occurrence_date": self._calculate_next_occurrence_date(task),
                "total_occurrences": self._count_total_occurrences(task)
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to get recurring task info: {str(e)}"
            }

    async def update_recurring_task(self, task_id: str, user_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a recurring task
        """
        try:
            # Get the existing task
            existing_task = self.task_service.get_task(task_id, user_id)
            if not existing_task:
                return {
                    "status": "error",
                    "message": "Task not found"
                }
            
            # Update the task using the task service
            from models.task_model import TaskUpdate
            task_update = TaskUpdate(**{k: v for k, v in update_data.items() if hasattr(TaskUpdate, k)})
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

    async def cancel_recurring_task(self, task_id: str, user_id: str) -> Dict[str, Any]:
        """
        Cancel a recurring task (prevent future occurrences)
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
            from models.task_model import TaskUpdate
            import json
            recurrence_rule = json.loads(task.recurrence_rule) if task.recurrence_rule else {}
            
            # Modify the end condition to end after the current occurrence
            recurrence_rule['end_condition'] = {
                'type': 'after_occurrences',
                'count': self._count_total_occurrences(task),  # End after current count
            }
            
            task_update = TaskUpdate(
                recurrence_rule=json.dumps(recurrence_rule)
            )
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
        return 1
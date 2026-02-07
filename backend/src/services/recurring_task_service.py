from sqlmodel import Session, select
from datetime import datetime
from typing import Optional
import uuid
from models.task_model import Task, RecurrenceRule
from models.event_model import EventLog
from dapr_integration.client import dapr_client
import json
import calendar
from datetime import timedelta


class RecurringTaskService:
    def __init__(self, session: Session):
        self.session = session

    def process_recurring_task_completion(self, task_id: str, user_id: str) -> Optional[Task]:
        """
        Process the completion of a recurring task and generate the next occurrence
        """
        # Get the completed task
        task_uuid = uuid.UUID(task_id)
        completed_task = self.session.get(Task, task_uuid)
        
        if not completed_task or str(completed_task.user_id) != user_id:
            return None
        
        # Check if the task has a recurrence rule
        if not completed_task.recurrence_rule:
            return completed_task
        
        # Parse the recurrence rule
        try:
            recurrence_rule_dict = json.loads(completed_task.recurrence_rule)
            recurrence_rule = RecurrenceRule.model_validate(recurrence_rule_dict)
        except (json.JSONDecodeError, ValueError):
            # If the recurrence rule is invalid, just return the completed task
            return completed_task
        
        # Check if the recurrence should continue
        should_continue = self._should_continue_recurrence(completed_task, recurrence_rule)
        
        if should_continue:
            # Create the next occurrence
            next_task = self._create_next_occurrence(completed_task, recurrence_rule)
            
            # Publish event for recurring task generation
            self._publish_recurring_task_event(
                str(completed_task.id), 
                str(next_task.id), 
                user_id, 
                recurrence_rule_dict
            )
            
            return next_task
        
        return completed_task

    def _should_continue_recurrence(self, task: Task, recurrence_rule: RecurrenceRule) -> bool:
        """
        Determine if a recurring task should continue based on its end condition
        """
        if not recurrence_rule.end_condition:
            # If no end condition, continue indefinitely
            return True
        
        end_condition = recurrence_rule.end_condition
        
        if end_condition.get("type") == "never":
            return True
        elif end_condition.get("type") == "on_date":
            end_date_str = end_condition.get("date")
            if end_date_str:
                try:
                    end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
                    return datetime.utcnow() < end_date
                except ValueError:
                    # If the date format is invalid, continue indefinitely
                    return True
        elif end_condition.get("type") == "after_occurrences":
            count = end_condition.get("count")
            if count:
                # Count how many occurrences have been completed
                # This would require querying the database for tasks with the same parent
                occurrence_count = self._count_occurrences(task)
                return occurrence_count < count
        
        return False

    def _count_occurrences(self, original_task: Task) -> int:
        """
        Count how many occurrences of a recurring task have been completed
        """
        # Find all tasks that have the same parent_task_id as the original task
        parent_task_id = original_task.parent_task_id or original_task.id
        
        query = select(Task).where(Task.parent_task_id == parent_task_id)
        occurrences = self.session.exec(query).all()
        
        return len(occurrences)

    def _create_next_occurrence(self, completed_task: Task, recurrence_rule: RecurrenceRule) -> Task:
        """
        Create the next occurrence of a recurring task
        """
        # Calculate the next due date based on the recurrence rule
        next_due_date = self._calculate_next_due_date(completed_task.due_date, recurrence_rule)
        next_reminder_time = self._calculate_next_reminder_time(completed_task.reminder_time, recurrence_rule)
        
        # Create a new task based on the completed task
        next_task_data = {
            "title": completed_task.title,
            "description": completed_task.description,
            "status": "pending",
            "priority": completed_task.priority,
            "due_date": next_due_date,
            "reminder_time": next_reminder_time,
            "recurrence_rule": completed_task.recurrence_rule,
            "parent_task_id": completed_task.parent_task_id or completed_task.id,  # Link to original recurring task
            "user_id": completed_task.user_id
        }
        
        next_task = Task.model_validate(next_task_data)
        next_task.created_at = datetime.utcnow()
        next_task.updated_at = datetime.utcnow()
        
        # Add to database
        self.session.add(next_task)
        self.session.commit()
        self.session.refresh(next_task)
        
        return next_task

    def _calculate_next_due_date(self, current_due_date: datetime, recurrence_rule: RecurrenceRule) -> Optional[datetime]:
        """
        Calculate the next due date based on the recurrence rule
        """
        if not current_due_date:
            return None
        
        if recurrence_rule.frequency == "daily":
            return current_due_date + timedelta(days=recurrence_rule.interval)
        elif recurrence_rule.frequency == "weekly":
            return current_due_date + timedelta(weeks=recurrence_rule.interval)
        elif recurrence_rule.frequency == "monthly":
            # Calculate next month, handling month overflow
            year = current_due_date.year
            month = current_due_date.month + recurrence_rule.interval
            
            while month > 12:
                year += 1
                month -= 12
            
            # Handle day overflow (e.g., Jan 31 + 1 month should be Feb 28/29, not Mar 3)
            day = min(current_due_date.day, calendar.monthrange(year, month)[1])
            
            return current_due_date.replace(year=year, month=month, day=day)
        elif recurrence_rule.frequency == "yearly":
            return current_due_date.replace(year=current_due_date.year + recurrence_rule.interval)
        
        return current_due_date

    def _calculate_next_reminder_time(self, current_reminder_time: datetime, recurrence_rule: RecurrenceRule) -> Optional[datetime]:
        """
        Calculate the next reminder time based on the recurrence rule
        """
        if not current_reminder_time:
            return None
        
        if recurrence_rule.frequency == "daily":
            return current_reminder_time + timedelta(days=recurrence_rule.interval)
        elif recurrence_rule.frequency == "weekly":
            return current_reminder_time + timedelta(weeks=recurrence_rule.interval)
        elif recurrence_rule.frequency == "monthly":
            # Calculate next month, handling month overflow
            year = current_reminder_time.year
            month = current_reminder_time.month + recurrence_rule.interval
            
            while month > 12:
                year += 1
                month -= 12
            
            # Handle day overflow (e.g., Jan 31 + 1 month should be Feb 28/29, not Mar 3)
            day = min(current_reminder_time.day, calendar.monthrange(year, month)[1])
            
            return current_reminder_time.replace(year=year, month=month, day=day)
        elif recurrence_rule.frequency == "yearly":
            return current_reminder_time.replace(year=current_reminder_time.year + recurrence_rule.interval)
        
        return current_reminder_time

    def _publish_recurring_task_event(self, original_task_id: str, new_task_id: str, user_id: str, recurrence_rule: dict):
        """
        Publish a recurring task generation event via Dapr
        """
        event_data = {
            "event_type": "recurring_task_generated",
            "original_task_id": original_task_id,
            "new_task_id": new_task_id,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "payload": {
                "recurrence_rule": recurrence_rule,
                "occurrence_number": self._get_occurrence_number(original_task_id)
            }
        }
        
        # Publish the event asynchronously
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(
            dapr_client.publish_event("pubsub", "task-events", event_data)
        )
        loop.close()

    def _get_occurrence_number(self, original_task_id: str) -> int:
        """
        Get the occurrence number for a recurring task
        """
        # Count how many tasks have the same parent_task_id
        query = select(Task).where(Task.parent_task_id == uuid.UUID(original_task_id))
        occurrences = self.session.exec(query).all()
        return len(occurrences) + 1  # +1 because we're about to create the next one

    async def handle_recurring_task_event(self, event_data: dict) -> bool:
        """
        Handle recurring task events received from the event stream
        """
        try:
            event_type = event_data.get("event_type")
            task_id = event_data.get("task_id")
            user_id = event_data.get("user_id")
            payload = event_data.get("payload", {})
            
            if event_type == "recurring_task_generated":
                # Handle the event when a recurring task is generated
                original_task_id = payload.get("original_task_id")
                new_task_id = payload.get("new_task_id")
                
                print(f"Recurring task generated: {original_task_id} -> {new_task_id}")
                
                # In a real implementation, we might want to update some state or trigger other actions
                return True
            elif event_type == "task_completed":
                # Process the completion to generate the next occurrence if needed
                task = self.get_task(task_id, user_id)
                if task and task.recurrence_rule:
                    next_task = self.process_recurring_task_completion(task_id, user_id)
                    if next_task:
                        # Publish event for the newly generated task
                        from services.event_service import EventService
                        event_service = EventService(self.session)
                        
                        await event_service.publish_task_event(
                            "recurring_task_generated",
                            str(next_task.id),
                            user_id,
                            {
                                "original_task_id": task_id,
                                "recurrence_rule": task.recurrence_rule,
                                "occurrence_number": self._get_occurrence_number(task_id)
                            }
                        )
                
                return True
            else:
                print(f"Unknown event type for recurring task service: {event_type}")
                return False
                
        except Exception as e:
            print(f"Error handling recurring task event: {str(e)}")
            return False

    def process_recurring_task_event(self, event_data: dict) -> bool:
        """
        Process recurring task events received from the event stream
        """
        try:
            event_type = event_data.get("event_type")
            task_id = event_data.get("task_id")
            user_id = event_data.get("user_id")
            payload = event_data.get("payload", {})

            if event_type == "recurring_task_generated":
                # Process the event when a recurring task is generated
                original_task_id = payload.get("original_task_id")
                new_task_id = payload.get("new_task_id")

                print(f"Recurring task generated: {original_task_id} -> {new_task_id}")

                # In a real implementation, we might want to update some state or trigger other actions
                return True
            else:
                print(f"Unknown event type for recurring task service: {event_type}")
                return False

        except Exception as e:
            print(f"Error processing recurring task event: {str(e)}")
            return False
from sqlmodel import Session, select
from datetime import datetime
from typing import Optional
import uuid
from models.task_model import Task, TaskCreate, TaskUpdate, RecurrenceRule, TaskTagLink
from models.event_model import EventLog, EventLogCreate
from models.tag_model import Tag
from dapr_integration.client import dapr_client
import json


class TaskService:
    def __init__(self, session: Session):
        self.session = session

    def create_task(self, task_create: TaskCreate, user_id: str) -> Task:
        """
        Create a new task, handling recurrence if specified
        """
        # Create the task
        task_data = task_create.model_dump()
        task_data['user_id'] = uuid.UUID(user_id)
        
        task = Task.model_validate(task_data)
        task.created_at = datetime.utcnow()
        task.updated_at = datetime.utcnow()
        
        # Add to database
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        
        # Publish event for task creation
        self._publish_task_event("task_created", str(task.id), user_id, {
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "recurrence_rule": task.recurrence_rule
        })
        
        return task

    def get_task(self, task_id: str, user_id: str) -> Optional[Task]:
        """
        Get a specific task by ID for a specific user
        """
        task_uuid = uuid.UUID(task_id)
        task = self.session.get(Task, task_uuid)
        
        if task and str(task.user_id) == user_id:
            return task
        return None

    def get_tasks(self, user_id: str, filters: dict = None) -> list[Task]:
        """
        Get all tasks for a specific user with optional filters
        """
        query = select(Task).where(Task.user_id == uuid.UUID(user_id))
        
        # Apply filters if provided
        if filters:
            if filters.get('status'):
                query = query.where(Task.status == filters['status'])
            if filters.get('priority'):
                query = query.where(Task.priority == filters['priority'])
            if filters.get('due_after'):
                query = query.where(Task.due_date >= filters['due_after'])
            if filters.get('due_before'):
                query = query.where(Task.due_date <= filters['due_before'])
        
        tasks = self.session.exec(query).all()
        return tasks

    def update_task(self, task_id: str, task_update: TaskUpdate, user_id: str) -> Optional[Task]:
        """
        Update a task, handling recurrence if specified
        """
        task = self.get_task(task_id, user_id)
        if not task:
            return None
        
        # Track which fields are being updated
        update_data = task_update.model_dump(exclude_unset=True)
        previous_values = {}
        
        for field, value in update_data.items():
            previous_values[field] = getattr(task, field)
            setattr(task, field, value)
        
        task.updated_at = datetime.utcnow()
        
        # Update the database
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        
        # Publish event for task update
        self._publish_task_event("task_updated", task_id, user_id, {
            "updated_fields": update_data,
            "previous_values": previous_values
        })
        
        return task

    def delete_task(self, task_id: str, user_id: str) -> bool:
        """
        Delete a task
        """
        task = self.get_task(task_id, user_id)
        if not task:
            return False
        
        self.session.delete(task)
        self.session.commit()
        
        # Publish event for task deletion
        self._publish_task_event("task_deleted", task_id, user_id, {})
        
        return True

    def complete_task(self, task_id: str, user_id: str) -> Optional[Task]:
        """
        Mark a task as completed, handling recurrence if specified
        """
        task = self.get_task(task_id, user_id)
        if not task:
            return None
        
        # Update task status and completion time
        task.status = "completed"
        task.completed_at = datetime.utcnow()
        task.updated_at = datetime.utcnow()
        
        # Update the database
        self.session.add(task)
        self.session.commit()
        self.session.refresh(task)
        
        # Publish event for task completion
        self._publish_task_event("task_completed", task_id, user_id, {
            "completion_method": "manual"
        })
        
        # Handle recurrence if the task has a recurrence rule
        if task.recurrence_rule:
            self._handle_recurrence(task)
        
        return task

    def _handle_recurrence(self, completed_task: Task):
        """
        Handle the recurrence logic when a recurring task is completed
        """
        if not completed_task.recurrence_rule:
            return
        
        # Parse the recurrence rule
        recurrence_rule_dict = json.loads(completed_task.recurrence_rule)
        recurrence_rule = RecurrenceRule.model_validate(recurrence_rule_dict)
        
        # Check if the recurrence should continue
        should_continue = self._should_continue_recurrence(completed_task, recurrence_rule)
        
        if should_continue:
            # Create the next occurrence
            next_task = self._create_next_occurrence(completed_task, recurrence_rule)
            
            # Publish event for recurring task generation
            self._publish_task_event("recurring_task_generated", str(next_task.id), str(completed_task.user_id), {
                "original_task_id": str(completed_task.id),
                "recurrence_rule": recurrence_rule_dict,
                "occurrence_number": self._get_occurrence_number(completed_task)
            })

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
            end_date = datetime.fromisoformat(end_condition.get("date"))
            return datetime.utcnow() < end_date
        elif end_condition.get("type") == "after_occurrences":
            # Count how many occurrences have been completed
            # This would require querying the database for tasks with the same parent
            # For simplicity, we'll assume it continues for now
            return True
        
        return False

    def _create_next_occurrence(self, completed_task: Task, recurrence_rule: RecurrenceRule) -> Task:
        """
        Create the next occurrence of a recurring task
        """
        # Create a new task based on the completed task
        next_task_data = {
            "title": completed_task.title,
            "description": completed_task.description,
            "status": "pending",
            "priority": completed_task.priority,
            "due_date": self._calculate_next_due_date(completed_task.due_date, recurrence_rule),
            "reminder_time": self._calculate_next_reminder_time(completed_task.reminder_time, recurrence_rule),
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

    def _calculate_next_due_date(self, current_due_date: datetime, recurrence_rule: RecurrenceRule) -> datetime:
        """
        Calculate the next due date based on the recurrence rule
        """
        if not current_due_date:
            return None
        
        import calendar
        from datetime import timedelta
        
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

    def _calculate_next_reminder_time(self, current_reminder_time: datetime, recurrence_rule: RecurrenceRule) -> datetime:
        """
        Calculate the next reminder time based on the recurrence rule
        """
        if not current_reminder_time:
            return None
        
        import calendar
        from datetime import timedelta
        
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

    def _get_occurrence_number(self, task: Task) -> int:
        """
        Get the occurrence number for a recurring task
        """
        # This would typically involve counting previous occurrences
        # For simplicity, we'll return 1
        return 1

    def add_tags_to_task(self, task_id: str, tag_ids: list[str], user_id: str) -> bool:
        """
        Add tags to a task
        """
        task = self.get_task(task_id, user_id)
        if not task:
            return False
        
        from models.tag_model import TaskTagLink
        success = True
        
        for tag_id in tag_ids:
            try:
                tag_uuid = uuid.UUID(tag_id)
                
                # Verify the tag belongs to the user
                tag_query = select(Tag).where(
                    Tag.id == tag_uuid,
                    Tag.user_id == uuid.UUID(user_id)
                )
                tag = self.session.exec(tag_query).first()
                
                if not tag:
                    continue  # Skip invalid tags
                
                # Create the association
                task_tag_link = TaskTagLink(task_id=uuid.UUID(task_id), tag_id=tag_uuid)
                
                # Check if the association already exists
                existing_link = self.session.get(TaskTagLink, (uuid.UUID(task_id), tag_uuid))
                if not existing_link:
                    self.session.add(task_tag_link)
                
            except ValueError:
                # Invalid UUID
                success = False
                continue
        
        try:
            self.session.commit()
        except Exception:
            self.session.rollback()
            success = False
        
        return success

    def remove_tags_from_task(self, task_id: str, tag_ids: list[str], user_id: str) -> bool:
        """
        Remove tags from a task
        """
        task = self.get_task(task_id, user_id)
        if not task:
            return False
        
        from models.tag_model import TaskTagLink
        success = True
        
        for tag_id in tag_ids:
            try:
                tag_uuid = uuid.UUID(tag_id)
                
                # Verify the tag belongs to the user
                tag_query = select(Tag).where(
                    Tag.id == tag_uuid,
                    Tag.user_id == uuid.UUID(user_id)
                )
                tag = self.session.exec(tag_query).first()
                
                if not tag:
                    continue  # Skip invalid tags
                
                # Remove the association
                task_tag_link = self.session.get(TaskTagLink, (uuid.UUID(task_id), tag_uuid))
                if task_tag_link:
                    self.session.delete(task_tag_link)
                
            except ValueError:
                # Invalid UUID
                success = False
                continue
        
        try:
            self.session.commit()
        except Exception:
            self.session.rollback()
            success = False
        
        return success

    def get_task_with_tags(self, task_id: str, user_id: str) -> Optional[Task]:
        """
        Get a task with its associated tags
        """
        task = self.get_task(task_id, user_id)
        if not task:
            return None
        
        # Get associated tags
        from models.tag_model import TaskTagLink
        tag_query = select(Tag).join(TaskTagLink).where(TaskTagLink.task_id == uuid.UUID(task_id))
        tags = self.session.exec(tag_query).all()
        task.tags = tags
        
        return task

    def _publish_task_event(self, event_type: str, task_id: str, user_id: str, payload: dict):
        """
        Publish a task-related event via Dapr
        """
        event_data = {
            "event_type": event_type,
            "task_id": task_id,
            "user_id": user_id,
            "timestamp": datetime.utcnow().isoformat(),
            "payload": payload
        }
        
        # Publish the event asynchronously
        import asyncio
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(
            dapr_client.publish_event("pubsub", "task-events", event_data)
        )
        loop.close()
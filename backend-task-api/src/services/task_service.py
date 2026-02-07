from sqlmodel import select, or_
from typing import List, Optional, Dict, Any
from models.task import Task, TaskCreate, TaskUpdate
from models.user import User
import uuid
import json
from datetime import datetime, timedelta
from sqlmodel.ext.asyncio.session import AsyncSession


class TaskService:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create_task(self, task_create: TaskCreate, user_id: uuid.UUID) -> Task:
        task = Task(
            **task_create.dict(),
            user_id=user_id
        )
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def get_tasks(
        self, 
        user_id: uuid.UUID,
        filters: Optional[Dict[str, Any]] = None,
        search: Optional[str] = None,
        sort_by: str = "created_at",
        order: str = "desc"
    ) -> List[Task]:
        statement = select(Task).where(Task.user_id == user_id)
        
        # Apply filters
        if filters:
            if "status" in filters:
                if filters["status"] == "completed":
                    statement = statement.where(Task.completed == True)
                elif filters["status"] == "pending":
                    statement = statement.where(Task.completed == False)
            
            if "priority" in filters:
                statement = statement.where(Task.priority == filters["priority"])
            
            if "due_after" in filters:
                statement = statement.where(Task.due_date >= filters["due_after"])
            
            if "due_before" in filters:
                statement = statement.where(Task.due_date <= filters["due_before"])
        
        # Apply search
        if search:
            search_pattern = f"%{search}%"
            statement = statement.where(
                or_(
                    Task.title.ilike(search_pattern),
                    Task.description.ilike(search_pattern)
                )
            )
        
        # Apply sorting
        sort_column = getattr(Task, sort_by, Task.created_at)
        if order == "desc":
            statement = statement.order_by(sort_column.desc())
        else:
            statement = statement.order_by(sort_column.asc())
        
        result = await self.session.execute(statement)
        return result.scalars().all()

    async def get_task(self, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
        statement = select(Task).where(Task.id == task_id, Task.user_id == user_id)
        result = await self.session.execute(statement)
        return result.scalar_one_or_none()

    async def update_task(self, task_id: uuid.UUID, task_update: TaskUpdate, user_id: uuid.UUID) -> Optional[Task]:
        task = await self.get_task(task_id, user_id)
        if not task:
            return None

        update_data = task_update.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(task, field, value)
        
        task.updated_at = datetime.utcnow()

        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def delete_task(self, task_id: uuid.UUID, user_id: uuid.UUID) -> bool:
        task = await self.get_task(task_id, user_id)
        if not task:
            return False

        await self.session.delete(task)
        await self.session.commit()
        return True

    async def toggle_task_completion(self, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
        task = await self.get_task(task_id, user_id)
        if not task:
            return None

        task.completed = not task.completed
        task.updated_at = datetime.utcnow()
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def complete_task(self, task_id: uuid.UUID, user_id: uuid.UUID) -> Optional[Task]:
        """Complete a task and create next occurrence if recurring"""
        task = await self.get_task(task_id, user_id)
        if not task:
            return None

        task.completed = True
        task.updated_at = datetime.utcnow()
        
        # Handle recurrence
        if task.recurrence_rule:
            next_task = await self._create_next_occurrence(task, user_id)
            if next_task:
                task.next_occurrence_id = next_task.id

        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        return task

    async def _create_next_occurrence(self, task: Task, user_id: uuid.UUID) -> Optional[Task]:
        """Create the next occurrence of a recurring task"""
        try:
            rule = json.loads(task.recurrence_rule)
            frequency = rule.get("frequency", "daily")
            interval = rule.get("interval", 1)
            
            # Calculate next due date
            base_date = task.due_date or datetime.utcnow()
            
            if frequency == "daily":
                next_due = base_date + timedelta(days=interval)
            elif frequency == "weekly":
                next_due = base_date + timedelta(weeks=interval)
            elif frequency == "monthly":
                # Add months (approximate)
                next_due = base_date + timedelta(days=30 * interval)
            elif frequency == "yearly":
                next_due = base_date + timedelta(days=365 * interval)
            else:
                return None
            
            # Create new task
            new_task = Task(
                title=task.title,
                description=task.description,
                priority=task.priority,
                due_date=next_due,
                reminder_time=task.reminder_time,
                recurrence_rule=task.recurrence_rule,
                parent_task_id=task.id,
                user_id=user_id,
                completed=False
            )
            
            self.session.add(new_task)
            await self.session.commit()
            await self.session.refresh(new_task)
            return new_task
            
        except (json.JSONDecodeError, KeyError):
            return None

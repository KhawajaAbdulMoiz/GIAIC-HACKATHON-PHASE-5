from sqlmodel import SQLModel, Field
from typing import Optional
from datetime import datetime
import uuid


class TaskBase(SQLModel):
    title: str
    description: Optional[str] = None
    completed: bool = False
    priority: str = "medium"  # low, medium, high, urgent
    due_date: Optional[datetime] = None
    reminder_time: Optional[datetime] = None
    recurrence_rule: Optional[str] = None  # JSON string for recurrence rules
    parent_task_id: Optional[uuid.UUID] = None
    next_occurrence_id: Optional[uuid.UUID] = None


class Task(TaskBase, table=True):
    __tablename__ = "task"
    
    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    title: str
    description: Optional[str] = None
    completed: bool = False
    priority: str = "medium"
    due_date: Optional[datetime] = None
    reminder_time: Optional[datetime] = None
    recurrence_rule: Optional[str] = None
    parent_task_id: Optional[uuid.UUID] = None
    next_occurrence_id: Optional[uuid.UUID] = None
    user_id: uuid.UUID
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class TaskRead(TaskBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime


class TaskCreate(TaskBase):
    title: str
    description: Optional[str] = None
    priority: str = "medium"
    due_date: Optional[datetime] = None
    reminder_time: Optional[datetime] = None
    recurrence_rule: Optional[str] = None


class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    completed: Optional[bool] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    reminder_time: Optional[datetime] = None
    recurrence_rule: Optional[str] = None

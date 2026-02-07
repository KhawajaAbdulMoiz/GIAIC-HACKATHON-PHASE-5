from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, TYPE_CHECKING
import uuid
from pydantic import BaseModel
from typing import List

if TYPE_CHECKING:
    from models.user_model import User  # Forward reference
    from models.tag_model import Tag  # Forward reference


class RecurrenceRule(BaseModel):
    frequency: str  # daily|weekly|monthly|yearly
    interval: int = 1
    days_of_week: Optional[List[str]] = None  # monday, tuesday, etc.
    day_of_month: Optional[int] = None  # 1-31
    end_condition: Optional[dict] = None  # {type: after_occurrences|on_date|never, count: int, date: str}


class TaskBase(SQLModel):
    title: str = Field(nullable=False, max_length=255)
    description: Optional[str] = Field(default=None)
    status: str = Field(default="pending", sa_column_kwargs={"server_default": "pending"})
    priority: str = Field(default="medium", sa_column_kwargs={"server_default": "medium"})  # low, medium, high, urgent
    due_date: Optional[datetime] = Field(default=None)
    reminder_time: Optional[datetime] = Field(default=None)
    recurrence_rule: Optional[str] = Field(default=None)  # JSON string representation of RecurrenceRule
    parent_task_id: Optional[uuid.UUID] = Field(default=None, foreign_key="tasks.id")
    next_occurrence_id: Optional[uuid.UUID] = Field(default=None, foreign_key="tasks.id")


class Task(TaskBase, table=True):
    __tablename__ = "tasks"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(nullable=False, foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    updated_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    completed_at: Optional[datetime] = Field(default=None)

    # Relationships
    user: "User" = Relationship(back_populates="tasks")
    tags: List["Tag"] = Relationship(back_populates="tasks", link_model="TaskTagLink")


class TaskRead(TaskBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]


class TaskCreate(TaskBase):
    pass


class TaskUpdate(SQLModel):
    title: Optional[str] = None
    description: Optional[str] = None
    status: Optional[str] = None
    priority: Optional[str] = None
    due_date: Optional[datetime] = None
    reminder_time: Optional[datetime] = None
    recurrence_rule: Optional[str] = None
    parent_task_id: Optional[uuid.UUID] = None
    next_occurrence_id: Optional[uuid.UUID] = None
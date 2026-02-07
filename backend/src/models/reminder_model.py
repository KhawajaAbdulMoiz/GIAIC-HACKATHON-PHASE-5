from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, TYPE_CHECKING
import uuid

if TYPE_CHECKING:
    from models.task_model import Task  # Forward reference
    from models.user_model import User  # Forward reference


class ReminderBase(SQLModel):
    task_id: uuid.UUID = Field(nullable=False, foreign_key="tasks.id")
    scheduled_time: datetime = Field(nullable=False)
    status: str = Field(default="scheduled", sa_column_kwargs={"server_default": "scheduled"})  # scheduled, sent, delivered, failed


class Reminder(ReminderBase, table=True):
    __tablename__ = "reminders"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    user_id: uuid.UUID = Field(nullable=False, foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)
    sent_at: Optional[datetime] = Field(default=None)

    # Relationships
    task: "Task" = Relationship(back_populates="reminders")
    user: "User" = Relationship(back_populates="reminders")


class ReminderRead(ReminderBase):
    id: uuid.UUID
    user_id: uuid.UUID
    created_at: datetime
    sent_at: Optional[datetime]


class ReminderCreate(ReminderBase):
    pass


class ReminderUpdate(SQLModel):
    scheduled_time: Optional[datetime] = None
    status: Optional[str] = None
    sent_at: Optional[datetime] = None


# Add the relationship to the Task model in a separate file or update the Task model
# Task.reminders = Relationship(back_populates="task")
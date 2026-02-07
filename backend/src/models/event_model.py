from sqlmodel import SQLModel, Field, Relationship
from datetime import datetime
from typing import Optional, TYPE_CHECKING
import uuid
from pydantic import BaseModel

if TYPE_CHECKING:
    from models.task_model import Task  # Forward reference
    from models.user_model import User  # Forward reference


class EventLogBase(SQLModel):
    event_type: str = Field(max_length=50, nullable=False)  # task_created, task_updated, etc.
    task_id: Optional[uuid.UUID] = Field(default=None, foreign_key="tasks.id")
    user_id: uuid.UUID = Field(nullable=False, foreign_key="users.id")
    payload: Optional[str] = Field(default=None)  # JSON string for event-specific data
    correlation_id: Optional[uuid.UUID] = Field(default_factory=uuid.uuid4)  # ID to correlate related events


class EventLog(EventLogBase, table=True):
    __tablename__ = "event_logs"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    timestamp: datetime = Field(default_factory=datetime.utcnow, nullable=False)

    # Relationships
    task: "Task" = Relationship(back_populates="events")
    user: "User" = Relationship(back_populates="events")


class EventLogRead(EventLogBase):
    id: uuid.UUID
    timestamp: datetime


class EventLogCreate(EventLogBase):
    pass


class EventLogUpdate(SQLModel):
    event_type: Optional[str] = None
    task_id: Optional[uuid.UUID] = None
    user_id: Optional[uuid.UUID] = None
    payload: Optional[str] = None
    correlation_id: Optional[uuid.UUID] = None


# Event Schema Definitions
class TaskCreatedEvent(BaseModel):
    event_type: str = "task_created"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class TaskUpdatedEvent(BaseModel):
    event_type: str = "task_updated"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class TaskCompletedEvent(BaseModel):
    event_type: str = "task_completed"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class TaskDeletedEvent(BaseModel):
    event_type: str = "task_deleted"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class RecurringTaskGeneratedEvent(BaseModel):
    event_type: str = "recurring_task_generated"
    original_task_id: str
    new_task_id: str
    user_id: str
    timestamp: str
    payload: dict


class ReminderScheduledEvent(BaseModel):
    event_type: str = "reminder_scheduled"
    task_id: str
    user_id: str
    scheduled_time: str
    timestamp: str
    payload: dict


class ReminderTriggeredEvent(BaseModel):
    event_type: str = "reminder_triggered"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class SyncTaskCreatedEvent(BaseModel):
    event_type: str = "sync_task_created"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class SyncTaskUpdatedEvent(BaseModel):
    event_type: str = "sync_task_updated"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class SyncTaskDeletedEvent(BaseModel):
    event_type: str = "sync_task_deleted"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class SyncTaskCompletedEvent(BaseModel):
    event_type: str = "sync_task_completed"
    task_id: str
    user_id: str
    timestamp: str
    payload: dict


class UserLoggedInEvent(BaseModel):
    event_type: str = "user_logged_in"
    user_id: str
    timestamp: str
    payload: dict


class UserLoggedOutEvent(BaseModel):
    event_type: str = "user_logged_out"
    user_id: str
    timestamp: str
    payload: dict
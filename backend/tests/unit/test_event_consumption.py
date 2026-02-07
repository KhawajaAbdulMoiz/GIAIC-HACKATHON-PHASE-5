import pytest
from unittest.mock import MagicMock, AsyncMock
from datetime import datetime
import uuid

from services.task_service import TaskService
from services.recurring_task_service import RecurringTaskService
from services.reminder_service import ReminderService
from models.task_model import Task


@pytest.fixture
def mock_session():
    session = MagicMock()
    return session


@pytest.fixture
def task_service(mock_session):
    return TaskService(mock_session)


@pytest.fixture
def recurring_task_service(mock_session):
    return RecurringTaskService(mock_session)


@pytest.fixture
def reminder_service(mock_session):
    return ReminderService(mock_session)


@pytest.mark.asyncio
async def test_handle_task_created_event(task_service):
    """
    Test handling of task created events
    """
    # Mock event data
    event_data = {
        "event_type": "task_created",
        "task_id": str(uuid.uuid4()),
        "user_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "payload": {
            "title": "Test Task",
            "description": "Test Description",
            "priority": "medium",
            "due_date": None,
            "tags": [],
            "recurrence_rule": None
        }
    }
    
    # Call the method to handle the event
    result = task_service.handle_task_event(event_data)
    
    # Assertions
    assert result is True


@pytest.mark.asyncio
async def test_handle_task_updated_event(task_service):
    """
    Test handling of task updated events
    """
    # Mock event data
    event_data = {
        "event_type": "task_updated",
        "task_id": str(uuid.uuid4()),
        "user_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "payload": {
            "updated_fields": {
                "status": "in_progress"
            },
            "previous_values": {
                "status": "pending"
            }
        }
    }
    
    # Call the method to handle the event
    result = task_service.handle_task_event(event_data)
    
    # Assertions
    assert result is True


@pytest.mark.asyncio
async def test_handle_task_completed_event(task_service):
    """
    Test handling of task completed events
    """
    # Mock event data
    event_data = {
        "event_type": "task_completed",
        "task_id": str(uuid.uuid4()),
        "user_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "payload": {
            "completion_method": "manual"
        }
    }
    
    # Call the method to handle the event
    result = task_service.handle_task_event(event_data)
    
    # Assertions
    assert result is True


@pytest.mark.asyncio
async def test_handle_recurring_task_generated_event(recurring_task_service):
    """
    Test handling of recurring task generated events
    """
    # Mock event data
    event_data = {
        "event_type": "recurring_task_generated",
        "original_task_id": str(uuid.uuid4()),
        "new_task_id": str(uuid.uuid4()),
        "user_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "payload": {
            "recurrence_rule": {
                "frequency": "daily",
                "interval": 1
            },
            "occurrence_number": 2
        }
    }
    
    # Call the method to handle the event
    result = recurring_task_service.process_recurring_task_event(event_data)
    
    # Assertions
    assert result is True


@pytest.mark.asyncio
async def test_handle_reminder_triggered_event(reminder_service):
    """
    Test handling of reminder triggered events
    """
    # Mock event data
    event_data = {
        "event_type": "reminder_triggered",
        "task_id": str(uuid.uuid4()),
        "user_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "payload": {
            "reminder_type": "due_date",
            "delivery_method": "push_notification"
        }
    }
    
    # Call the method to handle the event
    result = reminder_service.handle_reminder_event(event_data)
    
    # Assertions
    assert result is True


def test_process_scheduled_reminders(reminder_service):
    """
    Test processing of scheduled reminders
    """
    # Mock a reminder
    mock_reminder = MagicMock()
    mock_reminder.id = uuid.uuid4()
    mock_reminder.task_id = uuid.uuid4()
    mock_reminder.user_id = uuid.uuid4()
    mock_reminder.scheduled_time = datetime.utcnow()
    mock_reminder.status = "scheduled"
    
    # Mock the query result
    mock_query_result = MagicMock()
    mock_query_result.all.return_value = [mock_reminder]
    
    # Mock the session
    reminder_service.session.exec = MagicMock(return_value=mock_query_result)
    reminder_service.session.add = MagicMock()
    reminder_service.session.commit = MagicMock()
    
    # Mock the trigger notification method
    reminder_service._trigger_notification = MagicMock()
    
    # Call the method
    reminder_service.process_scheduled_reminders()
    
    # Assertions
    reminder_service.session.add.assert_called_once()
    reminder_service.session.commit.assert_called_once()
    reminder_service._trigger_notification.assert_called_once_with(mock_reminder)
import pytest
from unittest.mock import AsyncMock, MagicMock
from datetime import datetime
import uuid

from services.event_service import EventService
from models.event_model import EventLog


@pytest.fixture
def mock_session():
    session = MagicMock()
    return session


@pytest.fixture
def event_service(mock_session):
    return EventService(mock_session)


@pytest.mark.asyncio
async def test_create_event_log(event_service, mock_session):
    """
    Test creating an event log entry
    """
    # Mock data
    event_type = "task_created"
    user_id = str(uuid.uuid4())
    task_id = str(uuid.uuid4())
    payload = {"title": "Test Task", "description": "Test Description"}
    
    # Call the method
    result = event_service.create_event_log(event_type, user_id, task_id, payload)
    
    # Assertions
    assert result is not None
    assert result.event_type == event_type
    assert result.user_id == uuid.UUID(user_id)
    assert result.task_id == uuid.UUID(task_id)
    assert result.payload == str(payload)
    
    # Verify session methods were called
    mock_session.add.assert_called_once()
    mock_session.commit.assert_called_once()


@pytest.mark.asyncio
async def test_get_events_for_user(event_service, mock_session):
    """
    Test getting events for a specific user
    """
    # Mock data
    user_id = str(uuid.uuid4())
    
    # Mock the query result
    mock_event = MagicMock(spec=EventLog)
    mock_event.id = uuid.uuid4()
    mock_event.event_type = "task_created"
    mock_event.user_id = uuid.UUID(user_id)
    mock_event.task_id = uuid.uuid4()
    mock_event.payload = '{"title": "Test Task"}'
    mock_event.timestamp = datetime.utcnow()
    
    mock_exec_result = MagicMock()
    mock_exec_result.all.return_value = [mock_event]
    mock_session.exec.return_value = mock_exec_result
    
    # Call the method
    result = event_service.get_events_for_user(user_id)
    
    # Assertions
    assert len(result) == 1
    assert result[0].event_type == "task_created"


@pytest.mark.asyncio
async def test_publish_task_event_success(event_service):
    """
    Test successful publishing of a task event
    """
    # Mock the dapr client
    event_service.dapr_client = AsyncMock()
    event_service.dapr_client.publish_event = AsyncMock(return_value=True)
    
    # Mock the create_event_log method
    event_service.create_event_log = MagicMock()
    
    # Test data
    event_type = "task_created"
    task_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    payload = {"title": "Test Task"}
    
    # Call the method
    result = await event_service.publish_task_event(event_type, task_id, user_id, payload)
    
    # Assertions
    assert result is True
    event_service.dapr_client.publish_event.assert_called_once()
    event_service.create_event_log.assert_called_once()


@pytest.mark.asyncio
async def test_publish_task_event_failure(event_service):
    """
    Test failure when publishing a task event
    """
    # Mock the dapr client to return False
    event_service.dapr_client = AsyncMock()
    event_service.dapr_client.publish_event = AsyncMock(return_value=False)
    
    # Mock the create_event_log method
    event_service.create_event_log = MagicMock()
    
    # Test data
    event_type = "task_created"
    task_id = str(uuid.uuid4())
    user_id = str(uuid.uuid4())
    payload = {"title": "Test Task"}
    
    # Call the method
    result = await event_service.publish_task_event(event_type, task_id, user_id, payload)
    
    # Assertions
    assert result is False
    event_service.dapr_client.publish_event.assert_called_once()
    # create_event_log should still be called even if pubsub fails
    event_service.create_event_log.assert_called_once()
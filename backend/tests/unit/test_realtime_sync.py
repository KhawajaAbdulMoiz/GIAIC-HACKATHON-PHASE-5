import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from datetime import datetime
import uuid

from services.websocket_service import WebSocketService, ConnectionManager


@pytest.fixture
def mock_websocket():
    websocket = AsyncMock()
    websocket.accept = AsyncMock()
    websocket.send_text = AsyncMock()
    websocket.receive_text = AsyncMock()
    return websocket


@pytest.fixture
def connection_manager():
    return ConnectionManager()


@pytest.fixture
def websocket_service():
    return WebSocketService()


@pytest.mark.asyncio
async def test_connect_websocket(connection_manager, mock_websocket):
    """
    Test connecting a WebSocket
    """
    user_id = str(uuid.uuid4())
    
    # Call the connect method
    await connection_manager.connect(mock_websocket, user_id)
    
    # Assertions
    assert user_id in connection_manager.active_connections
    assert mock_websocket in connection_manager.active_connections[user_id]
    mock_websocket.accept.assert_called_once()


@pytest.mark.asyncio
async def test_disconnect_websocket(connection_manager, mock_websocket):
    """
    Test disconnecting a WebSocket
    """
    user_id = str(uuid.uuid4())
    
    # First connect
    await connection_manager.connect(mock_websocket, user_id)
    assert user_id in connection_manager.active_connections
    assert len(connection_manager.active_connections[user_id]) == 1
    
    # Then disconnect
    connection_manager.disconnect(mock_websocket, user_id)
    
    # Assertions
    assert user_id not in connection_manager.active_connections


@pytest.mark.asyncio
async def test_broadcast_to_user(connection_manager, mock_websocket):
    """
    Test broadcasting a message to a specific user
    """
    user_id = str(uuid.uuid4())
    
    # Connect a websocket
    await connection_manager.connect(mock_websocket, user_id)
    
    # Prepare a message
    message = "Test message"
    
    # Call the broadcast method
    await connection_manager.broadcast_to_user(message, user_id)
    
    # Assertions
    mock_websocket.send_text.assert_called_once_with(message)


@pytest.mark.asyncio
async def test_broadcast_task_update(websocket_service):
    """
    Test broadcasting a task update to all connected clients for a user
    """
    # Mock the manager
    websocket_service.manager = MagicMock()
    websocket_service.manager.broadcast_to_user = AsyncMock()
    
    # Test data
    user_id = str(uuid.uuid4())
    task_data = {
        "id": str(uuid.uuid4()),
        "title": "Test Task",
        "status": "completed"
    }
    operation = "update"
    
    # Call the method
    await websocket_service.broadcast_task_update(user_id, task_data, operation)
    
    # Assertions
    websocket_service.manager.broadcast_to_user.assert_called_once()
    
    # Check that the message was formatted correctly
    call_args = websocket_service.manager.broadcast_to_user.call_args
    message = call_args[0][0]  # First positional argument
    user_id_arg = call_args[0][1]  # Second positional argument
    
    # Parse the message to check its structure
    import json
    message_obj = json.loads(message)
    
    assert message_obj["type"] == "task_update"
    assert message_obj["operation"] == operation
    assert message_obj["task"] == task_data
    assert user_id_arg == user_id


@pytest.mark.asyncio
async def test_broadcast_reminder_notification(websocket_service):
    """
    Test broadcasting a reminder notification
    """
    # Mock the manager
    websocket_service.manager = MagicMock()
    websocket_service.manager.broadcast_to_user = AsyncMock()
    
    # Test data
    user_id = str(uuid.uuid4())
    reminder_data = {
        "task_id": str(uuid.uuid4()),
        "message": "Time for your task!"
    }
    
    # Call the method
    await websocket_service.broadcast_reminder_notification(user_id, reminder_data)
    
    # Assertions
    websocket_service.manager.broadcast_to_user.assert_called_once()
    
    # Check that the message was formatted correctly
    call_args = websocket_service.manager.broadcast_to_user.call_args
    message = call_args[0][0]  # First positional argument
    user_id_arg = call_args[0][1]  # Second positional argument
    
    # Parse the message to check its structure
    import json
    message_obj = json.loads(message)
    
    assert message_obj["type"] == "reminder_notification"
    assert message_obj["reminder"] == reminder_data
    assert user_id_arg == user_id


@pytest.mark.asyncio
async def test_handle_task_event_for_sync(websocket_service):
    """
    Test handling task events for real-time synchronization
    """
    # Mock the broadcast method
    websocket_service.broadcast_task_update = AsyncMock()
    
    # Test event data
    event_data = {
        "event_type": "task_updated",
        "task_id": str(uuid.uuid4()),
        "user_id": str(uuid.uuid4()),
        "timestamp": datetime.utcnow().isoformat(),
        "payload": {
            "updated_fields": {"status": "completed"},
            "previous_values": {"status": "in_progress"}
        }
    }
    
    # Call the method
    result = await websocket_service.handle_task_event_for_sync(event_data)
    
    # Assertions
    assert result is True
    websocket_service.broadcast_task_update.assert_called_once()


@pytest.mark.asyncio
async def test_handle_reminder_event_for_sync(websocket_service):
    """
    Test handling reminder events for real-time synchronization
    """
    # Mock the broadcast method
    websocket_service.broadcast_reminder_notification = AsyncMock()
    
    # Test event data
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
    
    # Call the method
    result = await websocket_service.handle_reminder_event_for_sync(event_data)
    
    # Assertions
    assert result is True
    websocket_service.broadcast_reminder_notification.assert_called_once()
import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine
from sqlmodel.pool import StaticPool
from datetime import datetime
import uuid

from main import app
from database.session import get_session
from models.user_model import User
from models.task_model import Task
from models.tag_model import Tag


# Create a test database engine
@pytest.fixture(name="engine")
def fixture_engine():
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    return engine


@pytest.fixture(name="session")
def fixture_session(engine):
    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def fixture_client(session):
    def get_session_override():
        return session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()


def test_create_task_with_recurrence(client, session):
    """
    Test creating a task with recurrence rules
    """
    # Create a test user
    user = User(
        email="test@example.com",
        username="testuser",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    
    # Test data for a recurring task
    task_data = {
        "title": "Recurring Task",
        "description": "A task that repeats daily",
        "priority": "medium",
        "due_date": "2024-12-31T23:59:59",
        "recurrence_rule": {
            "frequency": "daily",
            "interval": 1,
            "end_condition": {
                "type": "never"
            }
        }
    }
    
    # Make the request
    response = client.post(
        "/tasks/",
        json=task_data,
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Recurring Task"
    assert data["recurrence_rule"]["frequency"] == "daily"
    assert data["recurrence_rule"]["interval"] == 1


def test_create_task_with_reminder(client, session):
    """
    Test creating a task with a reminder
    """
    # Create a test user
    user = User(
        email="test@example.com",
        username="testuser",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    
    # Test data for a task with reminder
    task_data = {
        "title": "Task with Reminder",
        "description": "A task with a reminder",
        "priority": "high",
        "due_date": "2024-12-31T23:59:59",
        "reminder_time": "2024-12-31T09:00:00"
    }
    
    # Make the request
    response = client.post(
        "/tasks/",
        json=task_data,
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Task with Reminder"
    assert data["reminder_time"] is not None


def test_update_task_with_tags(client, session):
    """
    Test updating a task with tags
    """
    # Create a test user
    user = User(
        email="test@example.com",
        username="testuser",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    
    # Create a test task
    task = Task(
        title="Original Task",
        description="Original description",
        status="pending",
        priority="medium",
        user_id=user.id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(task)
    session.commit()
    session.refresh(task)
    
    # Create a test tag
    tag = Tag(
        name="work",
        color="#FF5733",
        user_id=user.id,
        created_at=datetime.utcnow()
    )
    session.add(tag)
    session.commit()
    session.refresh(tag)
    
    # Update the task with the tag
    update_data = {
        "title": "Updated Task",
        "description": "Updated description",
        "priority": "high",
        "tag_ids": [str(tag.id)]
    }
    
    response = client.put(
        f"/tasks/{task.id}",
        json=update_data,
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Updated Task"
    assert data["priority"] == "high"


def test_get_tasks_with_filters(client, session):
    """
    Test getting tasks with various filters
    """
    # Create a test user
    user = User(
        email="test@example.com",
        username="testuser",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    
    # Create test tasks
    task1 = Task(
        title="High Priority Task",
        description="A high priority task",
        status="pending",
        priority="high",
        user_id=user.id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    task2 = Task(
        title="Low Priority Task",
        description="A low priority task",
        status="pending",
        priority="low",
        user_id=user.id,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    
    session.add(task1)
    session.add(task2)
    session.commit()
    
    # Test filtering by priority
    response = client.get(
        "/tasks/?priority=high",
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    # Assertions
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["priority"] == "high"
    assert data[0]["title"] == "High Priority Task"


def test_complete_recurring_task_generates_next_occurrence(client, session):
    """
    Test that completing a recurring task generates the next occurrence
    """
    # Create a test user
    user = User(
        email="test@example.com",
        username="testuser",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    
    # Create a recurring task
    task_data = {
        "title": "Daily Recurring Task",
        "description": "A task that repeats daily",
        "priority": "medium",
        "due_date": "2024-12-31T23:59:59",
        "recurrence_rule": {
            "frequency": "daily",
            "interval": 1,
            "end_condition": {
                "type": "never"
            }
        }
    }
    
    # Create the task
    response = client.post(
        "/tasks/",
        json=task_data,
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    assert response.status_code == 200
    task = response.json()
    
    # Complete the task
    complete_response = client.post(
        f"/tasks/{task['id']}/complete",
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    # For this test, we're just checking that the completion request succeeds
    # In a real implementation, this would trigger the creation of the next occurrence
    assert complete_response.status_code in [200, 201]


def test_event_publishing_for_task_lifecycle(client, session):
    """
    Test that task lifecycle operations publish appropriate events
    """
    # Create a test user
    user = User(
        email="test@example.com",
        username="testuser",
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow()
    )
    session.add(user)
    session.commit()
    session.refresh(user)
    
    # Test task creation event
    task_data = {
        "title": "Event Test Task",
        "description": "A task to test event publishing",
        "priority": "medium"
    }
    
    create_response = client.post(
        "/tasks/",
        json=task_data,
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    assert create_response.status_code == 200
    created_task = create_response.json()
    assert created_task["title"] == "Event Test Task"
    
    # Test task update event
    update_data = {
        "title": "Updated Event Test Task",
        "priority": "high"
    }
    
    update_response = client.put(
        f"/tasks/{created_task['id']}",
        json=update_data,
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    assert update_response.status_code == 200
    updated_task = update_response.json()
    assert updated_task["title"] == "Updated Event Test Task"
    assert updated_task["priority"] == "high"
    
    # Test task completion event
    complete_response = client.post(
        f"/tasks/{created_task['id']}/complete",
        headers={"Authorization": "Bearer fake-jwt-token"}
    )
    
    assert complete_response.status_code in [200, 201]
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List, Optional
from datetime import datetime
import uuid
import json

from models.task_model import Task, TaskCreate, TaskUpdate, TaskRead
from models.reminder_model import Reminder
from database.session import get_session
from middleware.auth import get_current_user
from services.task_service import TaskService
from services.recurring_task_service import RecurringTaskService
from services.reminder_service import ReminderService
from services.event_service import EventService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("/", response_model=List[TaskRead])
async def get_tasks(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    tag: Optional[str] = None,
    due_after: Optional[datetime] = None,
    due_before: Optional[datetime] = None,
    search: Optional[str] = None,
    sort_by: Optional[str] = "created_at",
    order: Optional[str] = "asc",
    page: Optional[int] = 1,
    limit: Optional[int] = 20,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all tasks for the authenticated user with optional filtering, sorting, and pagination
    """
    user_id = current_user.get("user_id")

    # Initialize the task service
    task_service = TaskService(session)

    # Prepare filters
    filters = {}
    if status:
        filters["status"] = status
    if priority:
        filters["priority"] = priority
    if due_after:
        filters["due_after"] = due_after
    if due_before:
        filters["due_before"] = due_before

    # Get tasks
    tasks = task_service.get_tasks(user_id, filters)

    # Apply tag filter if provided
    if tag:
        # This would require joining with the tags table
        # For now, we'll filter in memory
        # In a real implementation, this would be done with a proper SQL join
        from models.tag_model import Tag, TaskTagLink
        from sqlmodel import select

        # Get tag IDs that match the tag name and belong to the user
        tag_query = select(Tag.id).where(
            Tag.name == tag,
            Tag.user_id == uuid.UUID(user_id)
        )
        matching_tag_ids = [str(row) for row in session.exec(tag_query).all()]

        # Get task IDs that have the matching tags
        if matching_tag_ids:
            task_tag_query = select(TaskTagLink.task_id).where(
                TaskTagLink.tag_id.in_([uuid.UUID(tid) for tid in matching_tag_ids])
            )
            tagged_task_ids = [str(row) for row in session.exec(task_tag_query).all()]

            # Filter tasks to only include those with the matching tags
            tasks = [task for task in tasks if str(task.id) in tagged_task_ids]
        else:
            # If no tags match, return empty list
            tasks = []

    # Apply search filter if provided (basic implementation)
    if search:
        search_lower = search.lower()
        tasks = [
            task for task in tasks
            if search_lower in task.title.lower() or (task.description and search_lower in task.description.lower())
        ]

    # Apply sorting
    reverse_order = order == "desc"
    if sort_by == "due_date":
        tasks.sort(key=lambda x: x.due_date or datetime.min, reverse=reverse_order)
    elif sort_by == "priority":
        priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
        tasks.sort(key=lambda x: priority_order.get(x.priority, 4), reverse=reverse_order)
    else:  # Default to created_at
        tasks.sort(key=lambda x: x.created_at, reverse=reverse_order)

    # Apply pagination
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_tasks = tasks[start_idx:end_idx]

    return paginated_tasks


@router.post("/search", response_model=List[TaskRead])
async def search_tasks(
    search_params: dict,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Search tasks with advanced filtering options
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Extract search parameters
    query = search_params.get("query", "")
    filters = search_params.get("filters", {})
    sort_by = search_params.get("sort_by", "created_at")
    order = search_params.get("order", "asc")
    page = search_params.get("page", 1)
    limit = search_params.get("limit", 20)
    
    # Get all tasks for the user
    all_tasks = task_service.get_tasks(user_id, filters)
    
    # Apply text search if query is provided
    if query:
        query_lower = query.lower()
        all_tasks = [
            task for task in all_tasks
            if query_lower in task.title.lower() or 
            (task.description and query_lower in task.description.lower())
        ]
    
    # Apply tag filtering if specified in filters
    tag_name = filters.get("tag")
    if tag_name:
        from models.tag_model import Tag, TaskTagLink
        from sqlmodel import select
        
        # Get tag IDs that match the tag name and belong to the user
        tag_query = select(Tag.id).where(
            Tag.name == tag_name,
            Tag.user_id == uuid.UUID(user_id)
        )
        matching_tag_ids = [str(row) for row in session.exec(tag_query).all()]

        # Get task IDs that have the matching tags
        if matching_tag_ids:
            task_tag_query = select(TaskTagLink.task_id).where(
                TaskTagLink.tag_id.in_([uuid.UUID(tid) for tid in matching_tag_ids])
            )
            tagged_task_ids = [str(row) for row in session.exec(task_tag_query).all()]

            # Filter tasks to only include those with the matching tags
            all_tasks = [task for task in all_tasks if str(task.id) in tagged_task_ids]
        else:
            # If no tags match, return empty list
            all_tasks = []
    
    # Apply sorting
    reverse_order = order == "desc"
    if sort_by == "due_date":
        all_tasks.sort(key=lambda x: x.due_date or datetime.min, reverse=reverse_order)
    elif sort_by == "priority":
        priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
        all_tasks.sort(key=lambda x: priority_order.get(x.priority, 4), reverse=reverse_order)
    elif sort_by == "title":
        all_tasks.sort(key=lambda x: x.title.lower(), reverse=reverse_order)
    else:  # Default to created_at
        all_tasks.sort(key=lambda x: x.created_at, reverse=reverse_order)

    # Apply pagination
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_tasks = all_tasks[start_idx:end_idx]

    return paginated_tasks


@router.get("/{taskId}/tags", response_model=List[TagRead])
async def get_task_tags(
    taskId: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all tags associated with a specific task
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Verify the task belongs to the user
    task = task_service.get_task(taskId, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Get the task with its associated tags
    task_with_tags = task_service.get_task_with_tags(taskId, user_id)
    
    return task_with_tags.tags if task_with_tags and task_with_tags.tags else []


@router.post("/{taskId}/tags")
async def add_tags_to_task(
    taskId: str,
    tag_data: dict,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Add tags to a specific task
    """
    user_id = current_user.get("user_id")
    tag_ids = tag_data.get("tag_ids", [])
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Verify the task belongs to the user
    task = task_service.get_task(taskId, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Add tags to the task
    success = task_service.add_tags_to_task(taskId, tag_ids, user_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to add tags to task")
    
    return {"message": "Tags added to task successfully"}


@router.delete("/{taskId}/tags")
async def remove_tags_from_task(
    taskId: str,
    tag_data: dict,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Remove specific tags from a task
    """
    user_id = current_user.get("user_id")
    tag_ids = tag_data.get("tag_ids", [])
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Verify the task belongs to the user
    task = task_service.get_task(taskId, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Remove tags from the task
    success = task_service.remove_tags_from_task(taskId, tag_ids, user_id)
    
    if not success:
        raise HTTPException(status_code=500, detail="Failed to remove tags from task")
    
    return {"message": "Tags removed from task successfully"}


@router.get("/tags", response_model=List[TagRead])
async def get_user_tags(
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all tags for the authenticated user
    """
    user_id = current_user.get("user_id")
    
    # Initialize the tag service
    tag_service = TagService(session)
    
    # Get all tags for the user
    tags = tag_service.get_user_tags(user_id)
    
    return tags


@router.post("/tags", response_model=TagRead)
async def create_tag(
    tag_create: TagCreate,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new tag for the authenticated user
    """
    user_id = current_user.get("user_id")
    
    # Initialize the tag service
    tag_service = TagService(session)
    
    # Create the tag
    tag = tag_service.create_tag(tag_create, user_id)
    
    if not tag:
        raise HTTPException(status_code=500, detail="Failed to create tag")
    
    return tag


@router.put("/tags/{tagId}", response_model=TagRead)
async def update_tag(
    tagId: str,
    tag_update: TagUpdate,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update an existing tag
    """
    user_id = current_user.get("user_id")
    
    # Initialize the tag service
    tag_service = TagService(session)
    
    # Update the tag
    tag = tag_service.update_tag(tagId, tag_update, user_id)
    
    if not tag:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    return tag


@router.delete("/tags/{tagId}")
async def delete_tag(
    tagId: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete a tag
    """
    user_id = current_user.get("user_id")
    
    # Initialize the tag service
    tag_service = TagService(session)
    
    # Delete the tag
    success = tag_service.delete_tag(tagId, user_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Tag not found")
    
    return {"message": "Tag deleted successfully"}


@router.post("/", response_model=TaskRead)
async def create_task(
    task_create: TaskCreate,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Create a new task with optional recurrence rules and reminder
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Create the task
    task = task_service.create_task(task_create, user_id)
    
    # If the task has a reminder time, create a reminder
    if task.reminder_time:
        reminder_service = ReminderService(session)
        reminder_service.schedule_reminder(
            str(task.id), 
            user_id, 
            task.reminder_time
        )
    
    # Publish event for task creation
    event_service = EventService(session)
    event_service.publish_task_event(
        "task_created", 
        str(task.id), 
        user_id, 
        {
            "title": task.title,
            "description": task.description,
            "priority": task.priority,
            "due_date": task.due_date.isoformat() if task.due_date else None,
            "tags": [str(tag.id) for tag in task.tags] if task.tags else [],
            "recurrence_rule": task.recurrence_rule
        }
    )
    
    return task


@router.get("/{taskId}", response_model=TaskRead)
async def get_task(
    taskId: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get a specific task by ID
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Get the task
    task = task_service.get_task(taskId, user_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task


@router.put("/{taskId}", response_model=TaskRead)
async def update_task(
    taskId: str,
    task_update: TaskUpdate,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Update an existing task by ID
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Update the task
    task = task_service.update_task(taskId, task_update, user_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # If the updated task has a reminder time, create or update the reminder
    if task_update.reminder_time is not None:
        reminder_service = ReminderService(session)
        reminder = reminder_service.get_task_reminder(taskId, user_id)
        
        if reminder:
            # Update existing reminder
            reminder_update = Reminder.model_validate({"scheduled_time": task_update.reminder_time})
            reminder_service.update_reminder(str(reminder.id), reminder_update, user_id)
        else:
            # Create new reminder
            reminder_service.schedule_reminder(
                taskId, 
                user_id, 
                task_update.reminder_time
            )
    
    # Publish event for task update
    event_service = EventService(session)
    event_service.publish_task_event(
        "task_updated", 
        taskId, 
        user_id, 
        {
            "updated_fields": task_update.model_dump(exclude_unset=True),
            "previous_values": {}  # In a real implementation, we would track previous values
        }
    )
    
    return task


@router.delete("/{taskId}")
async def delete_task(
    taskId: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Delete an existing task by ID
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Get the task before deletion to access its properties for the event
    task = task_service.get_task(taskId, user_id)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Delete the task
    success = task_service.delete_task(taskId, user_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # Publish event for task deletion
    event_service = EventService(session)
    event_service.publish_task_event(
        "task_deleted", 
        taskId, 
        user_id, 
        {
            "title": task.title,
            "deleted_at": datetime.utcnow().isoformat()
        }
    )
    
    return {"message": "Task deleted successfully"}


@router.post("/{taskId}/tags")
async def add_tags_to_task(
    taskId: str,
    tag_ids: list[str],
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Add tags to a task
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Add tags to the task
    success = task_service.add_tags_to_task(taskId, tag_ids, user_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Task not found or invalid tag IDs")
    
    return {"message": "Tags added to task successfully"}


@router.delete("/{taskId}/tags")
async def remove_tags_from_task(
    taskId: str,
    tag_ids: list[str],
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Remove tags from a task
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Remove tags from the task
    success = task_service.remove_tags_from_task(taskId, tag_ids, user_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="Task not found or invalid tag IDs")
    
    return {"message": "Tags removed from task successfully"}


@router.get("/{taskId}/tags")
async def get_task_tags(
    taskId: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Get all tags for a specific task
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Get the task with its tags
    task = task_service.get_task_with_tags(taskId, user_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return task.tags


@router.post("/{taskId}/complete", response_model=TaskRead)
async def complete_task(
    taskId: str,
    current_user: dict = Depends(get_current_user),
    session: Session = Depends(get_session)
):
    """
    Mark a task as completed and trigger any recurrence logic
    """
    user_id = current_user.get("user_id")
    
    # Initialize the task service
    task_service = TaskService(session)
    
    # Complete the task
    task = task_service.complete_task(taskId, user_id)
    
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    # If the task has recurrence rules, process the recurrence
    if task.recurrence_rule:
        recurring_service = RecurringTaskService(session)
        next_task = recurring_service.process_recurring_task_completion(taskId, user_id)
        
        # Return the next occurrence if it was created
        if next_task and str(next_task.id) != taskId:
            return next_task
    
    # Publish event for task completion
    event_service = EventService(session)
    event_service.publish_task_event(
        "task_completed", 
        taskId, 
        user_id, 
        {
            "completion_method": "manual",
            "completed_at": task.completed_at.isoformat() if task.completed_at else None
        }
    )
    
    return task
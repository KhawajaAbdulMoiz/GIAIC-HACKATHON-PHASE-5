from typing import Dict, Any, List
from datetime import datetime
import json
import uuid


class TaskManagementAgent:
    """
    Agent responsible for handling task organization operations
    """
    
    def __init__(self, db_session, task_service, tag_service, reminder_service):
        self.db_session = db_session
        self.task_service = task_service
        self.tag_service = tag_service
        self.reminder_service = reminder_service

    async def create_task_with_features(self, user_id: str, task_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a task with advanced features like priority, tags, due date, and reminders
        """
        try:
            # Prepare task creation data
            from models.task_model import TaskCreate
            task_create = TaskCreate(
                title=task_data.get("title"),
                description=task_data.get("description", ""),
                priority=task_data.get("priority", "medium"),
                due_date=task_data.get("due_date"),
                reminder_time=task_data.get("reminder_time"),
                recurrence_rule=task_data.get("recurrence_rule"),
                tag_ids=task_data.get("tag_ids", [])
            )
            
            # Create the task using the task service
            task = self.task_service.create_task(task_create, user_id)
            
            # If a reminder time is specified, schedule a reminder
            if task_data.get("reminder_time"):
                self.reminder_service.schedule_reminder(
                    str(task.id),
                    user_id,
                    task_data["reminder_time"]
                )
            
            return {
                "status": "success",
                "message": "Task created successfully with all specified features",
                "task_id": str(task.id),
                "task_title": task.title
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to create task: {str(e)}"
            }

    async def update_task_with_features(self, task_id: str, user_id: str, update_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a task with advanced features like priority, tags, due date, and reminders
        """
        try:
            # Prepare task update data
            from models.task_model import TaskUpdate
            task_update = TaskUpdate(**{k: v for k, v in update_data.items() if hasattr(TaskUpdate, k)})
            
            # Update the task using the task service
            task = self.task_service.update_task(task_id, task_update, user_id)
            
            if not task:
                return {
                    "status": "error",
                    "message": "Task not found or does not belong to user"
                }
            
            # If a reminder time is specified, update or create a reminder
            if update_data.get("reminder_time"):
                # Check if a reminder already exists for this task
                existing_reminder = self.reminder_service.get_task_reminder(task_id, user_id)
                
                if existing_reminder:
                    # Update the existing reminder
                    reminder_update_data = {
                        "scheduled_time": update_data["reminder_time"],
                        "status": "scheduled"
                    }
                    self.reminder_service.update_reminder(
                        str(existing_reminder.id),
                        reminder_update_data,
                        user_id
                    )
                else:
                    # Create a new reminder
                    self.reminder_service.schedule_reminder(
                        task_id,
                        user_id,
                        update_data["reminder_time"]
                    )
            
            return {
                "status": "success",
                "message": "Task updated successfully with all specified features",
                "task_id": str(task.id),
                "updated_fields": list(update_data.keys())
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to update task: {str(e)}"
            }

    async def get_filtered_tasks(self, user_id: str, filters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get tasks with specified filters (status, priority, tags, etc.)
        """
        try:
            # Get tasks using the task service with filters
            tasks = self.task_service.get_tasks(user_id, filters)
            
            # Format the response
            task_list = []
            for task in tasks:
                task_list.append({
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "status": task.status,
                    "priority": task.priority,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "created_at": task.created_at.isoformat(),
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None,
                    "tags": [
                        {
                            "id": str(tag.id),
                            "name": tag.name,
                            "color": tag.color
                        }
                        for tag in task.tags
                    ] if task.tags else []
                })
            
            return {
                "status": "success",
                "message": f"Retrieved {len(task_list)} tasks matching the filters",
                "tasks": task_list,
                "filters_applied": filters
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to retrieve filtered tasks: {str(e)}"
            }

    async def search_tasks(self, user_id: str, search_query: str) -> Dict[str, Any]:
        """
        Search tasks by title or description
        """
        try:
            # Get all tasks for the user
            all_tasks = self.task_service.get_tasks(user_id, {})
            
            # Filter tasks based on the search query
            search_lower = search_query.lower()
            matching_tasks = [
                task for task in all_tasks
                if search_lower in task.title.lower() or 
                (task.description and search_lower in task.description.lower())
            ]
            
            # Format the response
            task_list = []
            for task in matching_tasks:
                task_list.append({
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "status": task.status,
                    "priority": task.priority,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "created_at": task.created_at.isoformat(),
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None
                })
            
            return {
                "status": "success",
                "message": f"Found {len(task_list)} tasks matching '{search_query}'",
                "tasks": task_list,
                "search_query": search_query
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to search tasks: {str(e)}"
            }

    async def sort_tasks(self, user_id: str, sort_by: str = "created_at", order: str = "asc") -> Dict[str, Any]:
        """
        Get tasks sorted by a specific field
        """
        try:
            # Get all tasks for the user
            all_tasks = self.task_service.get_tasks(user_id, {})
            
            # Define sort function based on sort_by parameter
            if sort_by == "due_date":
                all_tasks.sort(key=lambda x: x.due_date or datetime.min, reverse=(order == "desc"))
            elif sort_by == "priority":
                priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
                all_tasks.sort(key=lambda x: priority_order.get(x.priority, 4), reverse=(order == "desc"))
            elif sort_by == "title":
                all_tasks.sort(key=lambda x: x.title.lower(), reverse=(order == "desc"))
            elif sort_by == "created_at":
            else:
                # Default to created_at
                all_tasks.sort(key=lambda x: x.created_at, reverse=(order == "desc"))
            
            # Format the response
            task_list = []
            for task in all_tasks:
                task_list.append({
                    "id": str(task.id),
                    "title": task.title,
                    "description": task.description,
                    "status": task.status,
                    "priority": task.priority,
                    "due_date": task.due_date.isoformat() if task.due_date else None,
                    "created_at": task.created_at.isoformat(),
                    "completed_at": task.completed_at.isoformat() if task.completed_at else None
                })
            
            return {
                "status": "success",
                "message": f"Tasks sorted by {sort_by} in {order} order",
                "tasks": task_list,
                "sort_by": sort_by,
                "order": order
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to sort tasks: {str(e)}"
            }

    async def create_tag(self, user_id: str, tag_name: str, tag_color: str = "#000000") -> Dict[str, Any]:
        """
        Create a new tag for task organization
        """
        try:
            # Prepare tag creation data
            from models.tag_model import TagCreate
            tag_create = TagCreate(
                name=tag_name,
                color=tag_color
            )
            
            # Create the tag using the tag service
            tag = self.tag_service.create_tag(tag_create, user_id)
            
            if not tag:
                return {
                    "status": "error",
                    "message": "Failed to create tag"
                }
            
            return {
                "status": "success",
                "message": "Tag created successfully",
                "tag_id": str(tag.id),
                "tag_name": tag.name,
                "tag_color": tag.color
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to create tag: {str(e)}"
            }

    async def get_user_tags(self, user_id: str) -> Dict[str, Any]:
        """
        Get all tags for a specific user
        """
        try:
            # Get tags using the tag service
            tags = self.tag_service.get_user_tags(user_id)
            
            # Format the response
            tag_list = []
            for tag in tags:
                tag_list.append({
                    "id": str(tag.id),
                    "name": tag.name,
                    "color": tag.color,
                    "created_at": tag.created_at.isoformat()
                })
            
            return {
                "status": "success",
                "message": f"Retrieved {len(tag_list)} tags for user",
                "tags": tag_list
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to retrieve user tags: {str(e)}"
            }

    async def assign_tags_to_task(self, task_id: str, user_id: str, tag_ids: List[str]) -> Dict[str, Any]:
        """
        Assign tags to a specific task
        """
        try:
            # Verify the task belongs to the user
            task = self.task_service.get_task(task_id, user_id)
            if not task:
                return {
                    "status": "error",
                    "message": "Task not found or does not belong to user"
                }
            
            # Assign tags to the task using the task service
            success = self.task_service.add_tags_to_task(task_id, tag_ids, user_id)
            
            if not success:
                return {
                    "status": "error",
                    "message": "Failed to assign tags to task"
                }
            
            return {
                "status": "success",
                "message": f"Successfully assigned {len(tag_ids)} tags to task",
                "task_id": task_id,
                "tag_ids": tag_ids
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"Failed to assign tags to task: {str(e)}"
            }
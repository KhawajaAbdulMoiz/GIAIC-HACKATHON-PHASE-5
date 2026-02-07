from sqlmodel import Session, select
from typing import List, Optional
import uuid
from models.tag_model import Tag, TagCreate, TagUpdate, TaskTagLink
from models.task_model import Task


class TagService:
    """
    Service for managing tags and their relationships to tasks
    """
    
    def __init__(self, session: Session):
        self.session = session

    def create_tag(self, tag_create: TagCreate, user_id: str) -> Optional[Tag]:
        """
        Create a new tag for a user
        """
        try:
            # Create the tag
            tag = Tag.model_validate(tag_create)
            tag.user_id = uuid.UUID(user_id)
            
            # Add to database
            self.session.add(tag)
            self.session.commit()
            self.session.refresh(tag)
            
            return tag
        except Exception as e:
            print(f"Error creating tag: {str(e)}")
            return None

    def get_tag(self, tag_id: str, user_id: str) -> Optional[Tag]:
        """
        Get a specific tag by ID for a specific user
        """
        tag_uuid = uuid.UUID(tag_id)
        
        # Query for the tag that belongs to the user
        query = select(Tag).where(
            Tag.id == tag_uuid,
            Tag.user_id == uuid.UUID(user_id)
        )
        
        tag = self.session.exec(query).first()
        return tag

    def get_user_tags(self, user_id: str) -> List[Tag]:
        """
        Get all tags for a specific user
        """
        query = select(Tag).where(Tag.user_id == uuid.UUID(user_id))
        tags = self.session.exec(query).all()
        return tags

    def update_tag(self, tag_id: str, tag_update: TagUpdate, user_id: str) -> Optional[Tag]:
        """
        Update an existing tag
        """
        # Get the existing tag
        tag = self.get_tag(tag_id, user_id)
        if not tag:
            return None
        
        # Update fields
        update_data = tag_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(tag, field, value)
        
        # Update the database
        self.session.add(tag)
        self.session.commit()
        self.session.refresh(tag)
        
        return tag

    def delete_tag(self, tag_id: str, user_id: str) -> bool:
        """
        Delete a tag (and its associations with tasks)
        """
        # Get the tag
        tag = self.get_tag(tag_id, user_id)
        if not tag:
            return False
        
        # Remove all associations with tasks
        task_tag_query = select(TaskTagLink).where(TaskTagLink.tag_id == tag.id)
        task_tag_links = self.session.exec(task_tag_query).all()
        
        for link in task_tag_links:
            self.session.delete(link)
        
        # Delete the tag itself
        self.session.delete(tag)
        self.session.commit()
        
        return True

    def get_task_tags(self, task_id: str, user_id: str) -> List[Tag]:
        """
        Get all tags associated with a specific task
        """
        task_uuid = uuid.UUID(task_id)
        
        # Verify the task belongs to the user
        task_query = select(Task).where(
            Task.id == task_uuid,
            Task.user_id == uuid.UUID(user_id)
        )
        task = self.session.exec(task_query).first()
        
        if not task:
            return []
        
        # Get tags associated with the task
        query = select(Tag).join(TaskTagLink).where(TaskTagLink.task_id == task_uuid)
        tags = self.session.exec(query).all()
        return tags

    def add_tag_to_task(self, task_id: str, tag_id: str, user_id: str) -> bool:
        """
        Associate a tag with a task
        """
        # Verify both the task and tag belong to the user
        task_uuid = uuid.UUID(task_id)
        tag_uuid = uuid.UUID(tag_id)
        
        task_query = select(Task).where(
            Task.id == task_uuid,
            Task.user_id == uuid.UUID(user_id)
        )
        task = self.session.exec(task_query).first()
        
        if not task:
            return False
        
        tag_query = select(Tag).where(
            Tag.id == tag_uuid,
            Tag.user_id == uuid.UUID(user_id)
        )
        tag = self.session.exec(tag_query).first()
        
        if not tag:
            return False
        
        # Check if the association already exists
        existing_link = self.session.get(TaskTagLink, (task_uuid, tag_uuid))
        if existing_link:
            return True  # Already associated
        
        # Create the association
        task_tag_link = TaskTagLink(task_id=task_uuid, tag_id=tag_uuid)
        self.session.add(task_tag_link)
        self.session.commit()
        
        return True

    def remove_tag_from_task(self, task_id: str, tag_id: str, user_id: str) -> bool:
        """
        Remove a tag association from a task
        """
        # Verify both the task and tag belong to the user
        task_uuid = uuid.UUID(task_id)
        tag_uuid = uuid.UUID(tag_id)
        
        task_query = select(Task).where(
            Task.id == task_uuid,
            Task.user_id == uuid.UUID(user_id)
        )
        task = self.session.exec(task_query).first()
        
        if not task:
            return False
        
        tag_query = select(Tag).where(
            Tag.id == tag_uuid,
            Tag.user_id == uuid.UUID(user_id)
        )
        tag = self.session.exec(tag_query).first()
        
        if not tag:
            return False
        
        # Find and remove the association
        task_tag_link = self.session.get(TaskTagLink, (task_uuid, tag_uuid))
        if not task_tag_link:
            return True  # Already not associated
        
        self.session.delete(task_tag_link)
        self.session.commit()
        
        return True

    def get_tasks_by_tag(self, tag_id: str, user_id: str) -> List[Task]:
        """
        Get all tasks associated with a specific tag
        """
        tag_uuid = uuid.UUID(tag_id)
        
        # Verify the tag belongs to the user
        tag_query = select(Tag).where(
            Tag.id == tag_uuid,
            Tag.user_id == uuid.UUID(user_id)
        )
        tag = self.session.exec(tag_query).first()
        
        if not tag:
            return []
        
        # Get tasks associated with the tag
        query = select(Task).join(TaskTagLink).where(TaskTagLink.tag_id == tag_uuid)
        tasks = self.session.exec(query).all()
        return tasks
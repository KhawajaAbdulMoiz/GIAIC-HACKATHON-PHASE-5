"""
Database migration script for Phase V Cloud-Native Todo Chatbot

This script creates all necessary tables for the advanced features:
- Tasks with recurrence rules
- Reminders
- Tags
- Event logs
"""

from sqlmodel import create_engine, Session, SQLModel
from alembic import op
import sqlalchemy as sa
from datetime import datetime
import uuid

# Import models to register them with SQLModel
from backend.src.models.user_model import User
from backend.src.models.task_model import Task
from backend.src.models.tag_model import Tag, TaskTagLink
from backend.src.models.reminder_model import Reminder
from backend.src.models.event_model import EventLog


def upgrade():
    """
    Create all tables for the application
    """
    # Create all tables defined in the models
    bind = op.get_bind()
    session = Session(bind=bind)
    
    # Create all tables
    SQLModel.metadata.create_all(bind=bind)
    
    print("All tables created successfully")


def downgrade():
    """
    Drop all tables (for rollback purposes)
    NOTE: This is destructive and should be used carefully
    """
    bind = op.get_bind()
    
    # Drop all tables
    SQLModel.metadata.drop_all(bind=bind)
    
    print("All tables dropped successfully")


# For direct execution
if __name__ == "__main__":
    upgrade()
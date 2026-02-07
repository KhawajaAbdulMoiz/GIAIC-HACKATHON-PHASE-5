from sqlmodel import create_engine, Session
from typing import Generator
import os
from contextlib import contextmanager

# Get database URL from environment variable or use default
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://user:password@localhost/todo_db")

# Create the engine
engine = create_engine(DATABASE_URL, echo=True)  # Set echo=True for SQL logging during development


def get_session() -> Generator[Session, None, None]:
    """Get a database session."""
    with Session(engine) as session:
        yield session


@contextmanager
def get_db_session():
    """Context manager for database sessions."""
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def create_db_and_tables():
    """Create database tables."""
    from models.user_model import User
    from models.task_model import Task
    from models.tag_model import Tag, TaskTagLink
    from models.reminder_model import Reminder
    from models.event_model import EventLog
    
    # Import all models to ensure they're registered with SQLModel
    from sqlmodel import SQLModel
    
    # Create all tables
    SQLModel.metadata.create_all(engine)
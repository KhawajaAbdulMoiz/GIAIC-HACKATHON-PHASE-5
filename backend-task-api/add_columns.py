"""Directly add columns to task table"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_engine(DATABASE_URL)

print("Adding new columns to task table...")

try:
    with engine.connect() as conn:
        # Add priority column
        try:
            conn.execute(text("ALTER TABLE task ADD COLUMN priority VARCHAR(20) DEFAULT 'medium'"))
            print("  - Added 'priority' column")
        except Exception as e:
            print(f"  - 'priority' column already exists or error: {str(e)[:50]}")

        # Add due_date column
        try:
            conn.execute(text("ALTER TABLE task ADD COLUMN due_date TIMESTAMP"))
            print("  - Added 'due_date' column")
        except Exception as e:
            print(f"  - 'due_date' column already exists or error: {str(e)[:50]}")

        # Add reminder_time column
        try:
            conn.execute(text("ALTER TABLE task ADD COLUMN reminder_time TIMESTAMP"))
            print("  - Added 'reminder_time' column")
        except Exception as e:
            print(f"  - 'reminder_time' column already exists or error: {str(e)[:50]}")

        # Add recurrence_rule column
        try:
            conn.execute(text("ALTER TABLE task ADD COLUMN recurrence_rule TEXT"))
            print("  - Added 'recurrence_rule' column")
        except Exception as e:
            print(f"  - 'recurrence_rule' column already exists or error: {str(e)[:50]}")

        # Add parent_task_id column
        try:
            conn.execute(text("ALTER TABLE task ADD COLUMN parent_task_id UUID"))
            print("  - Added 'parent_task_id' column")
        except Exception as e:
            print(f"  - 'parent_task_id' column already exists or error: {str(e)[:50]}")

        # Add next_occurrence_id column
        try:
            conn.execute(text("ALTER TABLE task ADD COLUMN next_occurrence_id UUID"))
            print("  - Added 'next_occurrence_id' column")
        except Exception as e:
            print(f"  - 'next_occurrence_id' column already exists or error: {str(e)[:50]}")

        conn.commit()

        # Verify columns
        result = conn.execute(text("""
            SELECT column_name, data_type FROM information_schema.columns
            WHERE table_name = 'task'
            ORDER BY ordinal_position
        """))
        print("\nTask table columns after migration:")
        for row in result:
            print(f"  {row[0]}: {row[1]}")

        print("\n[SUCCESS] Database migration completed!")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

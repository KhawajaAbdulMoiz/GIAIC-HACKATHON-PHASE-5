"""
Run database migration to add advanced task fields.
Execute this script to add the new columns for Part A features.
"""
import os
import sys
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("ERROR: DATABASE_URL not found in environment variables")
    sys.exit(1)

print(f"Connecting to database...")

engine = create_engine(DATABASE_URL)

migration_sql = """
-- Add priority column with default value 'medium'
ALTER TABLE task ADD COLUMN IF NOT EXISTS priority VARCHAR(20) DEFAULT 'medium';

-- Add due_date column
ALTER TABLE task ADD COLUMN IF NOT EXISTS due_date TIMESTAMP;

-- Add reminder_time column
ALTER TABLE task ADD COLUMN IF NOT EXISTS reminder_time TIMESTAMP;

-- Add recurrence_rule column (JSON string)
ALTER TABLE task ADD COLUMN IF NOT EXISTS recurrence_rule TEXT;

-- Add parent_task_id for recurring task relationships
ALTER TABLE task ADD COLUMN IF NOT EXISTS parent_task_id UUID;

-- Add next_occurrence_id for recurring task relationships
ALTER TABLE task ADD COLUMN IF NOT EXISTS next_occurrence_id UUID;
"""

try:
    with engine.connect() as conn:
        # Execute migration
        for statement in migration_sql.strip().split(';'):
            statement = statement.strip()
            if statement and not statement.startswith('--'):
                print(f"Executing: {statement[:50]}...")
                conn.execute(text(statement))
        
        conn.commit()
        
        # Verify columns
        result = conn.execute(text("""
            SELECT column_name, data_type, column_default 
            FROM information_schema.columns 
            WHERE table_name = 'task' 
            ORDER BY ordinal_position
        """))
        
        print("\n[OK] Migration completed successfully!")
        print("\nCurrent task table columns:")
        for row in result:
            print(f"  - {row[0]}: {row[1]} (default: {row[2]})")
            
except Exception as e:
    print(f"[ERROR] Migration failed: {e}")
    sys.exit(1)

print("\n[SUCCESS] Database is ready for Part A features!")

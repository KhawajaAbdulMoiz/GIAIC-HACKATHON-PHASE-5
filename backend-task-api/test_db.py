"""Test database connection and run migration"""
import os
import sys
from pathlib import Path

# Add the src directory to the path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    print("ERROR: DATABASE_URL not found in environment variables")
    sys.exit(1)

print("Testing database connection...")

try:
    engine = create_engine(DATABASE_URL)
    with engine.connect() as conn:
        # Test connection
        result = conn.execute(text("SELECT 1"))
        print("Connection successful!")

        # Check tables
        result = conn.execute(text("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema = 'public'
        """))
        tables = [row[0] for row in result]
        print(f"Tables found: {tables}")

        # Check task table
        if 'task' in tables:
            result = conn.execute(text("""
                SELECT column_name, data_type FROM information_schema.columns
                WHERE table_name = 'task'
                ORDER BY ordinal_position
            """))
            print("\nTask table columns:")
            for row in result:
                print(f"  {row[0]}: {row[1]}")
        else:
            print("\nNo task table found!")

except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

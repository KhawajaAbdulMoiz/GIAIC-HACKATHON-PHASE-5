-- Migration: Add advanced task fields for Part A features
-- Run this migration to add priority, due_date, reminder_time, recurrence_rule columns to the task table

-- Add priority column with default value 'medium'
ALTER TABLE task ADD COLUMN IF NOT EXISTS priority VARCHAR(20) DEFAULT 'medium';

-- Add due_date column
ALTER TABLE task ADD COLUMN IF NOT EXISTS due_date TIMESTAMP;

-- Add reminder_time column
ALTER TABLE task ADD COLUMN IF NOT EXISTS reminder_time TIMESTAMP;

-- Add recurrence_rule column (JSON string)
ALTER TABLE task ADD COLUMN IF NOT EXISTS recurrence_rule TEXT;

-- Add parent_task_id for recurring task relationships
ALTER TABLE task ADD COLUMN IF NOT EXISTS parent_task_id UUID REFERENCES task(id);

-- Add next_occurrence_id for recurring task relationships
ALTER TABLE task ADD COLUMN IF NOT EXISTS next_occurrence_id UUID REFERENCES task(id);

-- Create index on priority for faster filtering
CREATE INDEX IF NOT EXISTS idx_task_priority ON task(priority);

-- Create index on due_date for faster filtering and sorting
CREATE INDEX IF NOT EXISTS idx_task_due_date ON task(due_date);

-- Create index on user_id and completed for common queries
CREATE INDEX IF NOT EXISTS idx_task_user_completed ON task(user_id, completed);

-- Verify the migration
SELECT column_name, data_type, column_default 
FROM information_schema.columns 
WHERE table_name = 'task' 
ORDER BY ordinal_position;

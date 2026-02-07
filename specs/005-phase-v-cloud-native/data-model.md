# Data Model: Phase V Cloud-Native Todo Chatbot

## Overview

This document defines the data models for the Phase V Cloud-Native Todo Chatbot, focusing on advanced features including recurring tasks, reminders, priorities, and tags within an event-driven architecture.

## Core Entities

### 1. Task Entity

The Task entity represents a user's to-do item with advanced features.

```sql
Table: tasks
- id (UUID, PK) - Unique identifier for the task
- user_id (UUID, FK) - Reference to the user who owns the task
- title (VARCHAR(255)) - Title of the task
- description (TEXT) - Detailed description of the task
- status (ENUM: 'pending', 'in_progress', 'completed', 'cancelled') - Current status of the task
- priority (ENUM: 'low', 'medium', 'high', 'urgent') - Priority level of the task
- due_date (TIMESTAMP WITH TIME ZONE) - Date when the task is due
- reminder_time (TIMESTAMP WITH TIME ZONE) - Time when the user wants to be reminded
- created_at (TIMESTAMP WITH TIME ZONE) - When the task was created
- updated_at (TIMESTAMP WITH TIME ZONE) - When the task was last updated
- completed_at (TIMESTAMP WITH TIME ZONE) - When the task was completed (nullable)
- recurrence_rule (JSONB) - Defines recurrence pattern (nullable)
- parent_task_id (UUID, FK) - Reference to parent task for recurring tasks (nullable)
- next_occurrence_id (UUID, FK) - Reference to next occurrence (nullable)
```

#### Recurrence Rule Schema
```json
{
  "frequency": "daily|weekly|monthly|yearly",
  "interval": 1,
  "days_of_week": ["monday", "wednesday", "friday"],
  "day_of_month": 15,
  "end_condition": {
    "type": "after_occurrences|on_date|never",
    "count": 10,
    "date": "2024-12-31"
  }
}
```

### 2. Tag Entity

The Tag entity allows users to categorize tasks with multiple tags.

```sql
Table: tags
- id (UUID, PK) - Unique identifier for the tag
- user_id (UUID, FK) - Reference to the user who owns the tag
- name (VARCHAR(50)) - Name of the tag
- color (VARCHAR(7)) - Color code for the tag (e.g., "#FF5733")
- created_at (TIMESTAMP WITH TIME ZONE) - When the tag was created
```

### 3. Task-Tag Association

Many-to-many relationship between tasks and tags.

```sql
Table: task_tags
- task_id (UUID, FK) - Reference to the task
- tag_id (UUID, FK) - Reference to the tag
```

### 4. User Entity

The User entity represents a system user with associated preferences.

```sql
Table: users
- id (UUID, PK) - Unique identifier for the user
- email (VARCHAR(255), UNIQUE) - User's email address
- username (VARCHAR(50), UNIQUE) - User's chosen username
- created_at (TIMESTAMP WITH TIME ZONE) - When the user account was created
- updated_at (TIMESTAMP WITH TIME ZONE) - When the user account was last updated
- preferences (JSONB) - User preferences including timezone, notification settings
```

### 5. Reminder Entity

The Reminder entity tracks scheduled notifications.

```sql
Table: reminders
- id (UUID, PK) - Unique identifier for the reminder
- task_id (UUID, FK) - Reference to the associated task
- user_id (UUID, FK) - Reference to the user who owns the task
- scheduled_time (TIMESTAMP WITH TIME ZONE) - When the reminder should be sent
- status (ENUM: 'scheduled', 'sent', 'delivered', 'failed') - Current status of the reminder
- created_at (TIMESTAMP WITH TIME ZONE) - When the reminder was created
- sent_at (TIMESTAMP WITH TIME ZONE) - When the reminder was actually sent (nullable)
```

### 6. Event Log Entity

The Event Log entity tracks all task lifecycle events for audit purposes.

```sql
Table: event_logs
- id (UUID, PK) - Unique identifier for the event
- event_type (VARCHAR(50)) - Type of event (e.g., "task_created", "task_updated", "task_completed")
- task_id (UUID, FK) - Reference to the associated task (nullable)
- user_id (UUID, FK) - Reference to the user who triggered the event
- payload (JSONB) - Event-specific data
- timestamp (TIMESTAMP WITH TIME ZONE) - When the event occurred
- correlation_id (UUID) - ID to correlate related events
```

## Relationships

1. **User → Task**: One-to-many (one user can have many tasks)
2. **Task → Reminder**: One-to-one (one task can have one reminder)
3. **Task → Task**: Self-referencing for recurring tasks (parent_task_id, next_occurrence_id)
4. **Task ↔ Tag**: Many-to-many (tasks can have multiple tags, tags can be applied to multiple tasks)
5. **User → Tag**: One-to-many (one user can have many tags)
6. **User → Event Log**: One-to-many (one user can trigger many events)
7. **Task → Event Log**: One-to-many (one task can have many events)

## Indexes

For optimal performance, the following indexes should be created:

```sql
-- Task indexes
CREATE INDEX idx_tasks_user_id ON tasks(user_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_created_at ON tasks(created_at);
CREATE INDEX idx_tasks_parent_task_id ON tasks(parent_task_id);

-- Tag indexes
CREATE INDEX idx_tags_user_id ON tags(user_id);
CREATE INDEX idx_tags_name ON tags(name);

-- Task-Tag association indexes
CREATE INDEX idx_task_tags_task_id ON task_tags(task_id);
CREATE INDEX idx_task_tags_tag_id ON task_tags(tag_id);

-- Reminder indexes
CREATE INDEX idx_reminders_task_id ON reminders(task_id);
CREATE INDEX idx_reminders_user_id ON reminders(user_id);
CREATE INDEX idx_reminders_scheduled_time ON reminders(scheduled_time);
CREATE INDEX idx_reminders_status ON reminders(status);

-- Event log indexes
CREATE INDEX idx_event_logs_user_id ON event_logs(user_id);
CREATE INDEX idx_event_logs_task_id ON event_logs(task_id);
CREATE INDEX idx_event_logs_event_type ON event_logs(event_type);
CREATE INDEX idx_event_logs_timestamp ON event_logs(timestamp);
```

## Validation Rules

1. **Task Title**: Required, max 255 characters
2. **Task Status**: Must be one of the defined enum values
3. **Task Priority**: Must be one of the defined enum values
4. **Due Date**: Cannot be in the past when creating/updating
5. **Recurrence Rule**: Valid only if frequency is defined and follows schema
6. **Reminder Time**: Must be before due date if both are set
7. **Tags**: Max 10 tags per task
8. **User Email**: Must be unique and valid email format
9. **Username**: Must be unique and 3-50 characters

## State Transitions

Tasks can transition between states as follows:

```
pending → in_progress → completed
pending → cancelled
in_progress → pending
in_progress → completed
in_progress → cancelled
```

## Event Schema

### Task Created Event
```json
{
  "event_type": "task_created",
  "task_id": "uuid",
  "user_id": "uuid",
  "timestamp": "ISO8601",
  "payload": {
    "title": "string",
    "description": "string",
    "priority": "enum",
    "due_date": "ISO8601",
    "tags": ["tag_id"],
    "recurrence_rule": "object"
  }
}
```

### Task Updated Event
```json
{
  "event_type": "task_updated",
  "task_id": "uuid",
  "user_id": "uuid",
  "timestamp": "ISO8601",
  "payload": {
    "updated_fields": {
      "field_name": "new_value"
    },
    "previous_values": {
      "field_name": "old_value"
    }
  }
}
```

### Task Completed Event
```json
{
  "event_type": "task_completed",
  "task_id": "uuid",
  "user_id": "uuid",
  "timestamp": "ISO8601",
  "payload": {
    "completion_method": "manual|automated"
  }
}
```

### Recurring Task Generated Event
```json
{
  "event_type": "recurring_task_generated",
  "original_task_id": "uuid",
  "new_task_id": "uuid",
  "user_id": "uuid",
  "timestamp": "ISO8601",
  "payload": {
    "recurrence_rule": "object",
    "occurrence_number": "integer"
  }
}
```

### Reminder Triggered Event
```json
{
  "event_type": "reminder_triggered",
  "task_id": "uuid",
  "user_id": "uuid",
  "timestamp": "ISO8601",
  "payload": {
    "reminder_type": "due_date|custom",
    "delivery_method": "push_notification|email|sms"
  }
}
```
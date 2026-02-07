---
name: dapr-jobs-and-scheduling
description: Schedule and execute time-based jobs using Dapr Jobs API for reminders and recurring tasks.
---

# Dapr Jobs & Scheduling

## Instructions

1. **Job scheduling**
   - Schedule exact-time jobs
   - Avoid polling mechanisms

2. **Callbacks**
   - Handle job trigger callbacks
   - Ensure idempotent handlers

3. **Use cases**
   - Task reminders
   - Recurring task generation

## Best Practices
- Prefer Jobs API over cron polling
- Always handle retries safely
- Use unique job IDs

---
name: event-driven-system-design
description: Design event-driven architectures using Kafka and asynchronous communication patterns.
---

# Event-Driven System Design

## Instructions

1. **Event modeling**
   - Identify events (create, update, delete, complete)
   - Define event ownership
   - Ensure immutability

2. **Topic design**
   - Choose meaningful topic names
   - Separate concerns by topic
   - Plan retention policies

3. **Producer & consumer roles**
   - Producers emit events only
   - Consumers react independently
   - Avoid request-response coupling

## Best Practices
- Events represent facts, not commands
- Make events idempotent
- Never break event schemas
- Design consumers to be replay-safe

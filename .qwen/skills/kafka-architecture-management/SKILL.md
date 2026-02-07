---
name: kafka-architecture-management
description: Design, configure, and manage Kafka-based messaging systems for microservices.
---

# Kafka Architecture Management

## Instructions

1. **Kafka deployment**
   - Choose Strimzi or Redpanda
   - Define broker topology
   - Plan storage strategy

2. **Topic management**
   - Create topics
   - Configure partitions
   - Set replication factors

3. **Service integration**
   - Connect producers and consumers
   - Ensure delivery guarantees
   - Handle retries and failures

## Best Practices
- Start with low partitions
- Use compacted topics for state
- Avoid large messages
- Monitor consumer lag

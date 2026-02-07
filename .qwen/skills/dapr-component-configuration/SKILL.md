---
name: dapr-component-configuration
description: Configure Dapr components for Pub/Sub, State, Secrets, and Bindings in Kubernetes.
---

# Dapr Component Configuration

## Instructions

1. **Pub/Sub**
   - Configure Kafka or alternative brokers
   - Map topics correctly
   - Define consumer groups

2. **State stores**
   - Configure PostgreSQL or Redis
   - Ensure consistency requirements
   - Choose appropriate TTLs

3. **Secrets**
   - Use Kubernetes or cloud secret stores
   - Avoid hardcoded credentials

## Best Practices
- Use Dapr abstraction instead of SDKs
- Keep components environment-agnostic
- Store configs in YAML

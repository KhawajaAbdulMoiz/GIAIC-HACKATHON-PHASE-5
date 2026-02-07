---
name: dapr-service-invocation
description: Enable secure and reliable service-to-service communication using Dapr service invocation.
---

# Dapr Service Invocation

## Instructions

1. **Service discovery**
   - Replace hardcoded URLs
   - Use app-id based routing

2. **Invocation patterns**
   - HTTP-based invocation
   - Built-in retries and timeouts

3. **Security**
   - Use mTLS provided by Dapr
   - Avoid exposing internal services

## Best Practices
- Prefer invocation over direct service URLs
- Let Dapr handle retries
- Keep APIs backward compatible

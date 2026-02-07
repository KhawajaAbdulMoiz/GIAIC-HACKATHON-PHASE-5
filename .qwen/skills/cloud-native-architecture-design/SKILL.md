---
name: cloud-native-architecture-design
description: Design scalable, cloud-native and microservices-based architectures for Kubernetes environments.
---

# Cloud Native Architecture Design

## Instructions

1. **Architecture planning**
   - Identify services and responsibilities
   - Define synchronous vs asynchronous communication
   - Choose stateless vs stateful components

2. **Microservices boundaries**
   - Separate frontend, backend, and worker services
   - Avoid tight coupling
   - Design for independent scaling

3. **Scalability & resilience**
   - Horizontal scaling
   - Fault tolerance
   - Service isolation

## Best Practices
- Prefer loosely coupled services
- Design for failure
- Avoid shared databases across services
- Use Kubernetes-native patterns
- Keep services stateless where possible

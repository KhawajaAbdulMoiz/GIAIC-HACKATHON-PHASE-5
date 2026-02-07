# Feature Specification: Deploy Dapr Kafka OKE

**Feature Branch**: `001-deploy-dapr-kafka-oke` | **Created**: 2026-02-05 | **Status**: Draft
**Input**: User description: "Spec-Driven Specification – Phase V (Remaining Scope) Cloud-Native Todo Chatbot Local & Oracle Cloud Deployment with Dapr and Event Streaming --- ## 1. Specification Context This specification covers the **remaining scope of Phase V** for the Cloud-Native Todo Chatbot project. ### Completed Scope (Out of This Spec) The following items are **already implemented and verified** and are therefore **out of scope** for this specification: - Advanced Features: - Recurring Tasks - Due Dates & Reminders - Intermediate Features: - Priorities - Tags - Search, Filter, Sort - Event-driven architecture using Kafka - Dapr integration at application level This specification focuses **only on deployment, infrastructure, and operations**. --- ## 2. Objectives The objectives of this specification are: 1. Deploy the existing event-driven Todo Chatbot locally on Minikube 2. Deploy the same system to **Oracle Cloud Kubernetes Engine (OKE)** 3. Run **full Dapr capabilities** in both environments 4. Use **Kafka via Dapr Pub/Sub** (managed or self-hosted) 5. Establish CI/CD automation 6. Enable monitoring and logging for production readiness --- ## 3. Deployment Scope ### 3.1 Target Environments | Environment | Platform | |------------|----------| | Local | Minikube | | Cloud | Oracle Kubernetes Engine (OKE) | No other cloud providers are permitted in this phase. --- ## 4. Part B – Local Deployment Specification (Minikube) ### 4.1 Kubernetes Cluster - Minikube must be used as the local Kubernetes cluster - Cluster configuration must be reproducible - All services must run as Kubernetes workloads ### 4.2 Dapr on Minikube Dapr must be installed and initialized on Minikube with **full feature enablement**, including: - Pub/Sub - State Management - Bindings (cron) - Secrets - Service Invocation - Jobs API (if applicable) Dapr must run as sidecars attached to application pods. ### 4.3 Kafka for Local Environment - Kafka must be accessible to Dapr Pub/Sub - Acceptable local options: - Redpanda (recommended) - Kubernetes-native Kafka (e.g., Strimzi) - Application code must interact with Kafka **only via Dapr** ### 4.4 Local Validation Requirements - Task events must publish successfully - Reminder and recurring workflows must execute end-to-end - Services must communicate exclusively via Dapr APIs - Local setup must mirror cloud architecture as closely as possible --- ## 5. Part C – Oracle Cloud Deployment Specification (OKE) ### 5.1 Oracle Cloud Infrastructure - Oracle Cloud (Always Free or Trial) must be used - An OKE cluster must be provisioned - kubectl must be configured to access the cluster securely ### 5.2 Kubernetes Deployment - Existing Helm charts (from Phase IV) must be reused - No manual Kubernetes YAML editing is permitted - Deployments must be declarative and reproducible ### 5.3 Dapr on Oracle Kubernetes Engine - Dapr control plane must be installed on OKE - Full Dapr feature set must be enabled: - Pub/Sub - State Management - Bindings (cron) - Secrets - Service Invocation - Dapr components must be environment-specific but API-compatible ### 5.4 Kafka for Cloud Environment - Kafka must be provided via: - Redpanda Cloud (preferred), or - Confluent Cloud - Kafka access credentials must be stored securely - Kafka must be accessed **only through Dapr Pub/Sub components** - Kafka provider must be swappable without application code changes --- ## 6. CI/CD Pipeline Specification ### 6.1 Pipeline Platform - GitHub Actions must be used for CI/CD ### 6.2 CI Responsibilities - Build container images - Tag images deterministically - Push images to a container registry compatible with Oracle Cloud ### 6.3 CD Responsibilities - Deploy applications to OKE using Helm - Support rolling updates - Enable rollback on failure - No manual deployment steps after pipeline execution --- ## 7. Monitoring & Logging Specification ### 7.1 Monitoring - Kubernetes-level metrics must be collected - Application health endpoints must be exposed - Resource utilization (CPU, memory) must be observable ### 7.2 Logging - Logs must be centralized per service - Logs must include timestamps and service identifiers - Errors must be easily traceable across services ### 7.3 Observability Expectations - System behavior must be explainable - Failures must be diagnosable without direct pod access --- ## 8. Security & Configuration - Secrets must never be committed to source control - Secrets must be managed via: - Kubernetes Secrets, and/or - Dapr Secrets Store - Environment-specific configuration must be isolated - Principle of least privilege must be followed --- ## 9. Acceptance Criteria This specification is considered fulfilled when: - Application runs successfully on Minikube with Dapr - Application runs successfully on Oracle OKE - Kafka-backed workflows function via Dapr in both environments - CI/CD pipeline deploys without manual intervention - Monitoring and logging are operational - Architecture remains cloud-portable and spec-compliant --- ## 10. Compliance Statement All work must follow: Specification → Plan → Tasks → Agent Execution No manual infrastructure implementation is allowed. Any deviation from this specification requires: - Specification update - Agent review - Explicit approval This document is the authoritative reference for the remaining Phase V execution."

## Summary

This specification defines the **deployment and operational requirements** for the Cloud-Native Todo Chatbot project. The focus is on deploying the existing event-driven application to both local (Minikube) and Oracle Cloud (OKE) environments with full Dapr capabilities and Kafka via Dapr Pub/Sub.

## Scope of Feature

### In-Scope
- Local deployment on Minikube with full Dapr capabilities
- Cloud deployment on Oracle Kubernetes Engine (OKE)
- Dapr integration with full feature set (Pub/Sub, State Management, Secrets, Service Invocation, Bindings)
- Kafka integration via Dapr Pub/Sub in both environments
- CI/CD pipeline using GitHub Actions
- Monitoring and logging for production readiness
- Reuse of existing Helm charts from Phase IV

### Out-of-Scope
- Advanced features (recurring tasks, due dates & reminders)
- Intermediate features (priorities, tags, search/filter/sort)
- Event-driven architecture implementation (already implemented)
- Dapr integration at application level (already implemented)
- Manual Kubernetes YAML editing
- Other cloud providers besides Oracle Cloud

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Local Development Deployment (Priority: P1)

As a developer, I want to deploy the Todo Chatbot application locally on Minikube with full Dapr capabilities so that I can test and validate the event-driven workflows in a local environment that mirrors the cloud architecture.

**Why this priority**: This provides the foundation for local development and testing, which is essential for the development workflow and quality assurance.

**Independent Test**: Can be fully tested by deploying the application to Minikube, verifying Dapr sidecars are attached to all pods, confirming Kafka events are published via Dapr Pub/Sub, and validating that all existing features (recurring tasks, reminders, etc.) function correctly.

**Acceptance Scenarios**:

1. **Given** a fresh Minikube cluster, **When** I deploy the Todo Chatbot application with Dapr, **Then** all services run with Dapr sidecars and full feature set enabled (Pub/Sub, State Management, Secrets, Service Invocation, Bindings)
2. **Given** Kafka is available locally (Redpanda or Strimzi), **When** I configure Dapr Pub/Sub component, **Then** application code can publish and consume events via Dapr without direct Kafka client usage
3. **Given** the application is running locally, **When** I trigger recurring task or reminder workflows, **Then** events are published successfully and workflows execute end-to-end

---

### User Story 2 - Oracle Cloud Deployment (Priority: P2)

As a system administrator, I want to deploy the Todo Chatbot application to Oracle Kubernetes Engine (OKE) with full Dapr capabilities so that the application is available in a production environment with cloud-scale resources.

**Why this priority**: This is critical for production availability and scalability of the application, enabling it to serve real users.

**Independent Test**: Can be tested by provisioning an OKE cluster, deploying the application using existing Helm charts, verifying Dapr control plane is installed with full feature set, and confirming all application features work as expected in the cloud environment.

**Acceptance Scenarios**:

1. **Given** an OKE cluster is provisioned, **When** I install Dapr control plane, **Then** all Dapr capabilities (Pub/Sub, State Management, Secrets, Service Invocation, Bindings) are enabled and functioning
2. **Given** the application is deployed to OKE using Helm charts, **When** I access the application, **Then** all features work identically to the local deployment
3. **Given** managed Kafka is available (Redpanda Cloud or Confluent Cloud), **When** I configure Dapr Pub/Sub component with cloud credentials, **Then** application can publish and consume events via Dapr

---

### User Story 3 - CI/CD Automation (Priority: P3)

As a DevOps engineer, I want to establish a CI/CD pipeline using GitHub Actions so that application deployments to OKE are automated, reliable, and repeatable without manual intervention.

**Why this priority**: This is essential for maintaining deployment consistency, reducing human error, and enabling rapid, reliable releases to production.

**Independent Test**: Can be tested by pushing code changes to the repository and verifying that the GitHub Actions pipeline builds container images, pushes them to registry, and deploys to OKE without manual steps.

**Acceptance Scenarios**:

1. **Given** code changes are pushed to the repository, **When** CI/CD pipeline executes, **Then** container images are built and tagged deterministically
2. **Given** new images are built, **When** CD pipeline executes, **Then** application is deployed to OKE using Helm with rolling updates and rollback capability
3. **Given** a deployment failure, **When** rollback is triggered, **Then** the system reverts to the previous stable version automatically

---

### Edge Cases

- What happens when the OKE cluster is temporarily unavailable during deployment?
- How does the system handle Kafka unavailability in either environment?
- What happens when Dapr control plane is down in either environment?

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: System MUST deploy successfully to Minikube with Dapr sidecars attached to all application pods
- **FR-002**: System MUST enable full Dapr feature set on Minikube (Pub/Sub, State Management, Bindings, Secrets, Service Invocation)
- **FR-003**: System MUST connect to Kafka via Dapr Pub/Sub component on Minikube (using Redpanda or Strimzi)
- **FR-004**: System MUST deploy successfully to Oracle Kubernetes Engine (OKE) using existing Helm charts
- **FR-005**: System MUST install Dapr control plane on OKE with full feature set enabled
- **FR-006**: System MUST connect to managed Kafka via Dapr Pub/Sub component on OKE (using Redpanda Cloud or Confluent Cloud)
- **FR-007**: System MUST build container images via GitHub Actions CI pipeline
- **FR-008**: System MUST deploy to OKE via GitHub Actions CD pipeline with rolling updates
- **FR-009**: System MUST support automated rollback on deployment failure via GitHub Actions
- **FR-010**: System MUST collect and expose application health metrics in both environments
- **FR-011**: System MUST centralize logs per service with timestamps and identifiers in both environments
- **FR-012**: System MUST store secrets securely using Kubernetes Secrets and/or Dapr Secrets Store
- **FR-013**: System MUST validate that all existing features (recurring tasks, reminders, priorities, tags, search/filter/sort) function correctly in both environments
- **FR-014**: System MUST ensure local Minikube setup mirrors cloud architecture as closely as possible

- **FR-015**: System MUST support 1000 concurrent users with 99.9% availability in both environments

### Key Entities

- **Kubernetes Cluster**: Either Minikube (local) or Oracle Kubernetes Engine (cloud) hosting the application
- **Dapr Control Plane**: Distributed Application Runtime providing infrastructure abstractions
- **Dapr Sidecar**: Per-pod proxy providing Dapr capabilities to application containers
- **Kafka/Redpanda**: Event streaming platform accessed exclusively through Dapr Pub/Sub
- **Helm Charts**: Package manager for Kubernetes applications, reused from Phase IV
- **GitHub Actions Pipeline**: CI/CD platform for automated builds and deployments
- **Oracle Cloud Infrastructure**: Cloud provider resources including OKE and managed services

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Application successfully deploys to Minikube with 100% uptime during 24-hour validation period (100% success rate)
- **SC-002**: Application successfully deploys to Oracle OKE with 99.9% uptime during first week of operation (99.9% success rate)
- **SC-003**: All existing features (recurring tasks, reminders, priorities, tags, search/filter/sort) function identically in both environments (100% feature parity)
- **SC-004**: Dapr Pub/Sub successfully processes 99.9% of task events without loss in both environments (99.9% event delivery rate)
- **SC-005**: CI/CD pipeline completes deployment to OKE in under 10 minutes with zero manual intervention (100% automation rate)
- **SC-006**: Monitoring and logging are operational with metrics and logs accessible within 5 minutes of deployment (100% observability availability)
- **SC-007**: System maintains cloud-portability with ability to migrate to other Kubernetes providers within 2 weeks (100% portability compliance)

## Constitution Compliance *(mandatory)*

### Technology Stack Requirements

- **Frontend**: Next.js 16+ App Router + OpenAI ChatKit
- **Backend**: Python FastAPI
- **AI Framework**: OpenAI Agents SDK
- **MCP Server**: Official MCP SDK
- **ORM**: SQLModel
- **Database**: Neon Serverless PostgreSQL
- **Authentication**: Better Auth (JWT)
- **No manual coding**: AI agents via MCP tools only

### Security Requirements

- **Authentication**: All API and chat endpoints must enforce authentication and user ownership
- **JWT Verification**: JWT verification required on all API and chat endpoints
- **User Isolation**: Authenticated users can only read/write their own tasks
- **Secret Management**: No hardcoded secrets; all secrets via environment variables
- **Authorization**: User ID from JWT must match request context
- **Data Protection**: User data isolation enforced at API, tool, and database layers

### Quality Standards

- **Layer Separation**: Clear separation of frontend, backend, agent, and MCP layers
- **API Consistency**: Consistent JSON request/response formats
- **Error Handling**: Meaningful HTTP status codes
- **Frontend Responsiveness**: Frontend must be responsive and mobile-friendly
- **Code Quality**: Readable, maintainable generated code
- **No Orphaned Components**: No unused endpoints, tools, or models

### Architecture Requirements

- **Spec-First**: All functionality must be explicitly defined in specs before implementation
- **AI-native Architecture**: OpenAI Agents SDK used for all AI reasoning
- **MCP Tools**: MCP Server exposes task operations as tools
- **Stateless Design**: Server must remain stateless between requests
- **Agent Interaction**: AI agents must interact with the system exclusively via MCP tools
- **User Context**: Frontend must never bypass backend or MCP layers

## Assumptions

- The existing Todo Chatbot application with advanced features is fully implemented and tested
- Oracle Cloud account with necessary permissions is available
- Existing Helm charts from Phase IV are compatible with the current application state
- Network connectivity is available for both local and cloud deployments
- Appropriate cloud resources (OKE cluster, managed Kafka) are provisioned and accessible
- GitHub repository is properly configured for GitHub Actions
- Dapr supports all required features in both Minikube and OKE environments
- Existing application code properly uses Dapr APIs for all infrastructure interactions
# Quickstart Guide: Phase V Cloud-Native Todo Chatbot

## Overview

This guide provides a quick introduction to getting started with the Phase V Cloud-Native Todo Chatbot project, which implements an event-driven architecture using Kubernetes, Kafka, and Dapr.

## Prerequisites

- Docker and Docker Compose
- Minikube or access to a Kubernetes cluster
- Helm v3+
- Dapr CLI
- kubectl
- Node.js 18+ and npm
- Python 3.11+

## Local Setup

### 1. Clone the Repository

```bash
git clone <repository-url>
cd todo-full-stack-web-application
```

### 2. Install Dapr

```bash
# Install Dapr CLI
wget -q https://raw.githubusercontent.com/dapr/cli/master/install/install.sh -O - | /bin/bash

# Initialize Dapr in your Kubernetes cluster
dapr init -k
```

### 3. Start Local Infrastructure

```bash
# Start Minikube
minikube start

# Deploy Kafka using Strimzi
kubectl create -f https://strimzi.io/examples/latest/kafka/kafka-ephemeral-single.yaml -n default

# Wait for Kafka to be ready
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s
```

### 4. Deploy the Application

```bash
# Add the Dapr components
kubectl apply -f ./dapr-components/

# Deploy the application using Helm
helm install todo-chatbot ./helm-charts/todo-chatbot/ --wait

# Verify the deployment
kubectl get pods
```

## Architecture Overview

### Components

1. **Frontend Service**: Next.js application for user interface
2. **Backend API**: FastAPI service for business logic
3. **Chatbot Service**: AI-powered task management
4. **Dapr Sidecars**: Handle pub/sub, state management, and secrets
5. **Kafka Cluster**: Event streaming and messaging
6. **PostgreSQL**: Persistent data storage
7. **Redis**: Dapr state store

### Event Flows

1. **Task Creation**:
   - User creates task via frontend
   - Backend validates and stores in PostgreSQL
   - Dapr publishes "task-created" event to Kafka
   - Chatbot service consumes event for AI processing

2. **Reminder Processing**:
   - Reminder service schedules reminder via Dapr Jobs API
   - At scheduled time, Dapr triggers reminder event
   - Notification service sends reminder to user

3. **Recurring Tasks**:
   - When a recurring task is completed
   - Backend generates next occurrence
   - Dapr publishes "recurring-task-generated" event
   - Task appears in user's list

## Development Workflow

### 1. Making Changes to the Backend

```bash
# Navigate to the backend directory
cd backend/

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest

# Run the application locally (with Dapr sidecar)
dapr run --app-id backend --app-port 8000 -- python src/main.py
```

### 2. Making Changes to the Frontend

```bash
# Navigate to the frontend directory
cd frontend/

# Install dependencies
npm install

# Run tests
npm test

# Run the application locally
npm run dev
```

### 3. Updating Dapr Components

```bash
# Update the Dapr component files in ./dapr-components/
# Then apply changes to your cluster
kubectl apply -f ./dapr-components/
```

## Testing

### Unit Tests

```bash
# Backend unit tests
cd backend/
python -m pytest tests/unit/

# Frontend unit tests
cd frontend/
npm run test
```

### Integration Tests

```bash
# Run integration tests that require the full stack
cd backend/
python -m pytest tests/integration/
```

### Contract Tests

```bash
# Run contract tests to ensure API compliance
cd backend/
python -m pytest tests/contract/
```

## Deployment

### To Minikube (Local)

```bash
# Ensure Minikube is running
minikube start

# Deploy the application
helm upgrade --install todo-chatbot ./helm-charts/todo-chatbot/ --values ./helm-charts/todo-chatbot/values-dev.yaml
```

### To Cloud (AKS/GKE/OKE)

```bash
# Update the values file for your cloud environment
helm upgrade --install todo-chatbot ./helm-charts/todo-chatbot/ --values ./helm-charts/todo-chatbot/values-prod.yaml --set global.environment=production
```

## Monitoring and Debugging

### View Application Logs

```bash
# View logs for all pods
kubectl get pods
kubectl logs <pod-name>

# View logs with Dapr sidecar
kubectl logs <pod-name> -c daprd
```

### Access Dapr Dashboard

```bash
# Port-forward to the Dapr dashboard
kubectl port-forward svc/dapr-dashboard 8080:8080
```

### Monitor Kafka Topics

```bash
# List Kafka topics
kubectl exec -it my-cluster-kafka-0 -- /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --list

# Consume messages from a topic
kubectl exec -it my-cluster-kafka-0 -- /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic task-events --from-beginning
```

## Troubleshooting

### Common Issues

1. **Dapr Sidecar Not Starting**:
   - Check if Dapr runtime is properly initialized: `dapr status -k`
   - Verify component configurations in `./dapr-components/`

2. **Kafka Connection Issues**:
   - Verify Kafka cluster is running: `kubectl get kafka`
   - Check Kafka logs: `kubectl logs my-cluster-kafka-0`

3. **Service Discovery Problems**:
   - Ensure services are properly annotated with Dapr: `kubectl get pods -o yaml | grep dapr.io`
   - Check Dapr placement service: `kubectl logs -l app=dapr-placement-server`

### Useful Commands

```bash
# Check Dapr status
dapr status -k

# Get Dapr sidecar logs
kubectl logs <pod-name> -c daprd

# Check all services
kubectl get svc

# Check all pods
kubectl get pods

# Describe a pod for detailed information
kubectl describe pod <pod-name>

# Port forward to access services locally
kubectl port-forward svc/backend-service 8000:80
```

## Next Steps

1. Explore the API documentation at `/docs` endpoint
2. Review the event schemas in `./kafka-topics/`
3. Customize Dapr components in `./dapr-components/`
4. Update Helm charts in `./helm-charts/` for your environment
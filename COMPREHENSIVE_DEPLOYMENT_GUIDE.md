# Comprehensive Deployment Guide for Todo Chatbot Application

## Table of Contents
1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Local Deployment (Minikube)](#local-deployment-minikube)
4. [Cloud Deployment (AKS/GKE/OKE)](#cloud-deployment-aksgkeoke)
5. [Configuration Management](#configuration-management)
6. [Monitoring and Observability](#monitoring-and-observability)
7. [Troubleshooting](#troubleshooting)
8. [Scaling Guidelines](#scaling-guidelines)

## Overview

This guide provides step-by-step instructions for deploying the Todo Chatbot application in both local and cloud environments. The application follows a microservices architecture with Dapr for infrastructure abstraction and Kafka for event streaming.

## Prerequisites

### Local Deployment
- Docker Desktop with Kubernetes enabled
- Minikube
- kubectl
- Helm 3+
- Dapr CLI
- Python 3.11+
- Node.js 18+

### Cloud Deployment
- Access to cloud Kubernetes service (AKS, GKE, or OKE)
- Cloud CLI tools (az, gcloud, or oci)
- kubectl configured for your cluster
- Helm 3+
- Dapr CLI
- Docker or container registry access

## Local Deployment (Minikube)

### 1. Start Minikube
```bash
minikube start --driver=docker --cpus=4 --memory=8192
```

### 2. Install Dapr
```bash
dapr init -k
```

### 3. Deploy Kafka using Strimzi
```bash
kubectl create -f https://strimzi.io/examples/latest/kafka/kafka-ephemeral-single.yaml -n default
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s
```

### 4. Deploy Redis for Dapr State Store
```bash
kubectl apply -f https://raw.githubusercontent.com/dapr/quickstarts/master/deploy/redis/redis.yaml
```

### 5. Configure Dapr Components
```bash
kubectl apply -f dapr-components/
```

### 6. Build and Deploy Application
```bash
# Build container images
docker build -t todo-backend:latest -f backend/Dockerfile .
docker build -t todo-frontend:latest -f frontend/Dockerfile .
docker build -t todo-chatbot:latest -f chatbot/Dockerfile .

# Deploy using Helm
helm install todo-chatbot ./helm-charts/todo-chatbot/ --values ./helm-charts/todo-chatbot/values-dev.yaml
```

### 7. Verify Deployment
```bash
kubectl get pods
kubectl get services
kubectl port-forward svc/frontend-service 3000:80
```

## Cloud Deployment (AKS/GKE/OKE)

### 1. AKS Deployment

#### 1.1 Create Resource Group and AKS Cluster
```bash
# Create resource group
az group create --name todo-chatbot-rg --location eastus

# Create AKS cluster
az aks create \
  --resource-group todo-chatbot-rg \
  --name todo-chatbot-aks \
  --node-count 3 \
  --enable-addons monitoring \
  --generate-ssh-keys
```

#### 1.2 Connect to AKS
```bash
az aks get-credentials --resource-group todo-chatbot-rg --name todo-chatbot-aks
```

#### 1.3 Install Dapr
```bash
dapr init -k
```

#### 1.4 Deploy Managed Kafka (Confluent Cloud or Azure Event Hubs)
```bash
# Option 1: Use Azure Event Hubs as Kafka endpoint
# Follow Azure documentation to create Event Hub namespace with Kafka compatibility

# Option 2: Deploy Strimzi on AKS (for self-managed Kafka)
kubectl create -f https://strimzi.io/examples/latest/kafka/kafka-ephemeral-single.yaml -n default
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s
```

#### 1.5 Deploy Application
```bash
# Push images to container registry
az acr build --registry <your-acr-name> --image todo-backend:latest ./backend
az acr build --registry <your-acr-name> --image todo-frontend:latest ./frontend
az acr build --registry <your-acr-name> --image todo-chatbot:latest ./chatbot

# Update Helm values to use ACR images
# Edit ./helm-charts/todo-chatbot/values-prod.yaml

# Deploy using Helm
helm install todo-chatbot ./helm-charts/todo-chatbot/ --values ./helm-charts/todo-chatbot/values-prod.yaml
```

### 2. GKE Deployment

#### 2.1 Create GKE Cluster
```bash
# Set project ID
gcloud config set project <your-project-id>

# Create cluster
gcloud container clusters create todo-chatbot-gke \
  --zone=us-central1-a \
  --num-nodes=3 \
  --enable-autorepair \
  --enable-autoupgrade
```

#### 2.2 Connect to GKE
```bash
gcloud container clusters get-credentials todo-chatbot-gke --zone=us-central1-a
```

#### 2.3 Install Dapr and Deploy Application
```bash
# Install Dapr
dapr init -k

# Deploy Kafka (using Confluent Cloud or self-managed)
kubectl create -f https://strimzi.io/examples/latest/kafka/kafka-ephemeral-single.yaml -n default
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s

# Deploy application
# Push images to Google Container Registry
gcloud builds submit --tag gcr.io/<project-id>/todo-backend:latest ./backend
gcloud builds submit --tag gcr.io/<project-id>/todo-frontend:latest ./frontend
gcloud builds submit --tag gcr.io/<project-id>/todo-chatbot:latest ./chatbot

# Deploy using Helm
helm install todo-chatbot ./helm-charts/todo-chatbot/ --values ./helm-charts/todo-chatbot/values-prod.yaml
```

### 3. OKE Deployment

#### 3.1 Create OKE Cluster
```bash
# Using OCI CLI to create a cluster
oci ce cluster create --name todo-chatbot-oke --kubernetes-version v1.24.1
```

#### 3.2 Connect to OKE
```bash
# Get cluster kubeconfig
oci ce cluster create-kubeconfig --cluster-id <cluster-id> --file $HOME/.kube/config
```

#### 3.3 Install Dapr and Deploy Application
```bash
# Install Dapr
dapr init -k

# Deploy Kafka using Strimzi or Oracle Streaming
kubectl create -f https://strimzi.io/examples/latest/kafka/kafka-ephemeral-single.yaml -n default
kubectl wait kafka/my-cluster --for=condition=Ready --timeout=300s

# Deploy application
# Push images to Oracle Cloud Container Registry
docker tag todo-backend:latest <region>.ocir.io/<tenancy>/<repo>/todo-backend:latest
docker push <region>.ocir.io/<tenancy>/<repo>/todo-backend:latest

# Deploy using Helm
helm install todo-chatbot ./helm-charts/todo-chatbot/ --values ./helm-charts/todo-chatbot/values-prod.yaml
```

## Configuration Management

### 1. Environment Variables
All environment-specific configurations are managed through Kubernetes ConfigMaps and Secrets:

```yaml
# Example ConfigMap
apiVersion: v1
kind: ConfigMap
metadata:
  name: todo-app-config
data:
  LOG_LEVEL: "INFO"
  DATABASE_HOST: "postgres-service"
  KAFKA_BROKERS: "my-cluster-kafka-bootstrap:9092"
  DAPR_HTTP_PORT: "3500"
  DAPR_GRPC_PORT: "50001"
```

### 2. Secrets Management
Sensitive information is stored in Kubernetes Secrets:

```bash
# Create secrets
kubectl create secret generic db-secret \
  --from-literal=url="postgresql://user:pass@postgres:5432/todo_db"

kubectl create secret generic jwt-secret \
  --from-literal=secret="your-jwt-secret-key-here"
```

### 3. Dapr Component Configuration
Dapr components are configured separately:

```yaml
# Example pubsub component
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "my-cluster-kafka-bootstrap:9092"
  - name: consumerGroup
    value: "todo-chatbot-consumer"
```

## Monitoring and Observability

### 1. Prometheus and Grafana
Deploy monitoring stack:

```bash
# Add Prometheus community Helm repo
helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
helm repo update

# Install Prometheus and Grafana
helm install monitoring prometheus-community/kube-prometheus-stack \
  --namespace monitoring \
  --create-namespace
```

### 2. Distributed Tracing with Jaeger
```bash
# Install Jaeger
kubectl apply -f https://github.com/jaegertracing/jaeger-operator/releases/download/v1.40.0/jaeger-operator.yaml
kubectl apply -f https://raw.githubusercontent.com/dapr/quickstarts/master/deploy/jaeger/jaeger.yaml
```

### 3. Logging with Loki
```bash
# Add Grafana Helm repo
helm repo add grafana https://grafana.github.io/helm-charts

# Install Loki and Promtail
helm install loki grafana/loki-stack \
  --namespace logging \
  --create-namespace \
  --set grafana.enabled=false \
  --set promtail.enabled=true \
  --set loki.persistence.enabled=true
```

## Troubleshooting

### 1. Common Issues

#### Issue: Pods stuck in Pending state
**Solution:**
```bash
# Check node resources
kubectl top nodes

# Check for resource quotas
kubectl describe quota

# Check for node selectors or affinity rules
kubectl describe pod <pod-name>
```

#### Issue: Dapr sidecar not starting
**Solution:**
```bash
# Check Dapr status
dapr status -k

# Check Dapr control plane pods
kubectl get pods -n dapr-system

# Check Dapr logs
kubectl logs -n dapr-system <dapr-pod-name>
```

#### Issue: Kafka connectivity problems
**Solution:**
```bash
# Check Kafka pods
kubectl get pods -l strimzi.io/name=my-cluster-kafka

# Check Kafka logs
kubectl logs my-cluster-kafka-0

# Test connectivity from application pod
kubectl exec -it <app-pod> -- bash
curl -v my-cluster-kafka-bootstrap:9092
```

### 2. Diagnostic Commands

```bash
# Check all pods
kubectl get pods --all-namespaces

# Check service status
kubectl get services

# Check logs for specific pod
kubectl logs <pod-name> -c <container-name>

# Check Dapr sidecar logs
kubectl logs <pod-name> -c daprd

# Port forward for debugging
kubectl port-forward svc/<service-name> <local-port>:<service-port>
```

## Scaling Guidelines

### 1. Horizontal Pod Autoscaling (HPA)
Configure HPA for automatic scaling:

```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: backend-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: backend-deployment
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

### 2. Kafka Scaling
For high-throughput scenarios, scale Kafka:

```bash
# Scale Kafka brokers
kubectl patch kafka my-cluster --type='merge' -p='{"spec":{"kafka":{"replicas":3}}}'
```

### 3. Database Scaling
Consider the following for database scaling:
- Connection pooling
- Read replicas for read-heavy workloads
- Sharding for very large datasets
- Vertical scaling (more CPU/RAM) for compute-intensive operations
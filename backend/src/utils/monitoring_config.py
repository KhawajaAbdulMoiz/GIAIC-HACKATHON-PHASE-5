# Configuration for monitoring and observability stack
# This includes settings for Prometheus, Grafana, Loki, and Jaeger

import os
from typing import Dict, Any

# Environment-specific configuration
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
SERVICE_NAME = os.getenv("SERVICE_NAME", "todo-chatbot-backend")

# Prometheus configuration
PROMETHEUS_CONFIG = {
    "enabled": os.getenv("PROMETHEUS_ENABLED", "true").lower() == "true",
    "port": int(os.getenv("PROMETHEUS_PORT", "8000")),
    "endpoint": os.getenv("PROMETHEUS_ENDPOINT", "/metrics"),
    "scrape_interval": os.getenv("PROMETHEUS_SCRAPE_INTERVAL", "15s")
}

# OpenTelemetry configuration for distributed tracing
OTEL_CONFIG = {
    "service_name": SERVICE_NAME,
    "exporter_otlp_endpoint": os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "http://jaeger:4318"),
    "exporter_jaeger_endpoint": os.getenv("JAEGER_ENDPOINT", "http://jaeger:14268/api/traces"),
    "sampling_ratio": float(os.getenv("OTEL_SAMPLING_RATIO", "1.0"))
}

# Logging configuration
LOGGING_CONFIG = {
    "level": os.getenv("LOG_LEVEL", "INFO"),
    "format": os.getenv("LOG_FORMAT", "%(asctime)s - %(name)s - %(levelname)s - %(message)s"),
    "handlers": {
        "console": {
            "enabled": os.getenv("LOG_TO_CONSOLE", "true").lower() == "true",
            "level": os.getenv("CONSOLE_LOG_LEVEL", "INFO")
        },
        "file": {
            "enabled": os.getenv("LOG_TO_FILE", "false").lower() == "true",
            "filename": os.getenv("LOG_FILE_PATH", "logs/app.log"),
            "max_bytes": int(os.getenv("LOG_MAX_BYTES", "10485760")),  # 10MB
            "backup_count": int(os.getenv("LOG_BACKUP_COUNT", "5"))
        },
        "loki": {
            "enabled": os.getenv("LOG_TO_LOKI", "false").lower() == "true",
            "url": os.getenv("LOKI_URL", "http://loki:3100/loki/api/v1/push")
        }
    }
}

# Health check configuration
HEALTH_CHECK_CONFIG = {
    "enabled": True,
    "endpoint": "/health",
    "timeout": int(os.getenv("HEALTH_CHECK_TIMEOUT", "5")),
    "checks": [
        "database_connectivity",
        "external_api_availability",  # e.g., Dapr, Kafka
        "disk_space",
        "memory_usage"
    ]
}

# Metrics to collect
METRICS_CONFIG = {
    "http_requests_total": {
        "description": "Total number of HTTP requests",
        "enabled": True
    },
    "http_request_duration_seconds": {
        "description": "Duration of HTTP requests in seconds",
        "enabled": True,
        "buckets": [0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
    },
    "http_requests_in_progress": {
        "description": "Number of HTTP requests currently in progress",
        "enabled": True
    },
    "task_operations_total": {
        "description": "Total number of task operations (create, update, delete)",
        "enabled": True,
        "labels": ["operation", "status"]
    },
    "event_processing_duration_seconds": {
        "description": "Duration of event processing in seconds",
        "enabled": True,
        "buckets": [0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5]
    },
    "database_connections": {
        "description": "Database connection pool metrics",
        "enabled": True
    }
}

# AIOps configuration
AIOPS_CONFIG = {
    "enabled": os.getenv("AIOPS_ENABLED", "true").lower() == "true",
    "analysis_interval": int(os.getenv("AIOPS_ANALYSIS_INTERVAL", "300")),  # seconds
    "recommendations_endpoint": os.getenv("AIOPS_RECOMMENDATIONS_ENDPOINT", "http://aiops-service:8080/recommendations"),
    "metrics_to_analyze": [
        "response_time_p95",
        "error_rate",
        "throughput",
        "resource_utilization"
    ],
    "anomaly_detection": {
        "enabled": True,
        "threshold": float(os.getenv("ANOMALY_THRESHOLD", "2.0"))  # Standard deviations
    }
}

def get_config(environment: str = ENVIRONMENT) -> Dict[str, Any]:
    """
    Get configuration based on environment
    """
    config = {
        "environment": environment,
        "service_name": SERVICE_NAME,
        "prometheus": PROMETHEUS_CONFIG,
        "otel": OTEL_CONFIG,
        "logging": LOGGING_CONFIG,
        "health_check": HEALTH_CHECK_CONFIG,
        "metrics": METRICS_CONFIG,
        "aiops": AIOPS_CONFIG
    }
    
    # Environment-specific overrides
    if environment == "production":
        # Increase security and monitoring in production
        config["logging"]["level"] = os.getenv("LOG_LEVEL", "WARNING")
        config["aiops"]["enabled"] = True
        config["metrics"]["enabled"] = True
    elif environment == "staging":
        # Moderate monitoring for staging
        config["logging"]["level"] = os.getenv("LOG_LEVEL", "INFO")
        config["aiops"]["enabled"] = os.getenv("AIOPS_ENABLED", "true").lower() == "true"
    else:
        # Development settings
        config["logging"]["level"] = os.getenv("LOG_LEVEL", "DEBUG")
        config["aiops"]["enabled"] = False
    
    return config


# Default configuration
CONFIG = get_config()
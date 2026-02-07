from fastapi import HTTPException, status
from typing import Dict, Any
import logging

# Set up logging
logger = logging.getLogger(__name__)


class TaskAppException(Exception):
    """
    Base exception class for the task application
    """
    def __init__(self, message: str, error_code: str = "GENERAL_ERROR", status_code: int = 500):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code


class ValidationError(TaskAppException):
    """
    Exception raised for validation errors
    """
    def __init__(self, message: str, field: str = None):
        super().__init__(message, "VALIDATION_ERROR", status.HTTP_422_UNPROCESSABLE_ENTITY)
        self.field = field


class AuthenticationError(TaskAppException):
    """
    Exception raised for authentication errors
    """
    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message, "AUTHENTICATION_ERROR", status.HTTP_401_UNAUTHORIZED)


class AuthorizationError(TaskAppException):
    """
    Exception raised for authorization errors
    """
    def __init__(self, message: str = "Not authorized"):
        super().__init__(message, "AUTHORIZATION_ERROR", status.HTTP_403_FORBIDDEN)


class ResourceNotFoundError(TaskAppException):
    """
    Exception raised when a resource is not found
    """
    def __init__(self, resource_type: str, resource_id: str):
        message = f"{resource_type} with ID {resource_id} not found"
        super().__init__(message, "RESOURCE_NOT_FOUND", status.HTTP_404_NOT_FOUND)
        self.resource_type = resource_type
        self.resource_id = resource_id


class ConflictError(TaskAppException):
    """
    Exception raised when there's a conflict (e.g., duplicate resource)
    """
    def __init__(self, message: str):
        super().__init__(message, "CONFLICT_ERROR", status.HTTP_409_CONFLICT)


class RateLimitError(TaskAppException):
    """
    Exception raised when rate limit is exceeded
    """
    def __init__(self, message: str = "Rate limit exceeded"):
        super().__init__(message, "RATE_LIMIT_ERROR", status.HTTP_429_TOO_MANY_REQUESTS)


def handle_error(error: Exception) -> Dict[str, Any]:
    """
    Centralized error handler that returns appropriate responses
    """
    if isinstance(error, TaskAppException):
        logger.error(f"{error.error_code}: {error.message}")
        return {
            "error": error.error_code,
            "message": error.message,
            "status_code": error.status_code
        }
    elif isinstance(error, HTTPException):
        logger.error(f"HTTP {error.status_code}: {error.detail}")
        return {
            "error": "HTTP_ERROR",
            "message": str(error.detail),
            "status_code": error.status_code
        }
    else:
        # Log the full exception for debugging
        logger.exception("Unhandled exception occurred")
        return {
            "error": "INTERNAL_SERVER_ERROR",
            "message": "An internal server error occurred",
            "status_code": 500
        }


def validate_input(data: Dict[str, Any], required_fields: list, field_validations: Dict[str, callable] = None) -> Dict[str, Any]:
    """
    Validate input data
    """
    validated_data = {}
    
    # Check required fields
    for field in required_fields:
        if field not in data or data[field] is None:
            raise ValidationError(f"Field '{field}' is required", field)
        validated_data[field] = data[field]
    
    # Run field-specific validations if provided
    if field_validations:
        for field, validator in field_validations.items():
            if field in data:
                try:
                    validated_data[field] = validator(data[field])
                except ValueError as e:
                    raise ValidationError(str(e), field)
    
    return validated_data
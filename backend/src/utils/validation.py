import re
from typing import Union, Optional
from bleach import clean
from html import escape
import validators


def sanitize_text(text: str, max_length: int = 1000) -> str:
    """
    Sanitize text input by removing potentially harmful content
    """
    if not isinstance(text, str):
        raise ValueError("Input must be a string")
    
    if len(text) > max_length:
        raise ValueError(f"Text exceeds maximum length of {max_length} characters")
    
    # Remove potentially harmful HTML tags and attributes
    sanitized = clean(text, strip=True)
    
    # Escape any remaining HTML characters
    sanitized = escape(sanitized)
    
    return sanitized


def validate_email(email: str) -> str:
    """
    Validate email format
    """
    if not isinstance(email, str):
        raise ValueError("Email must be a string")
    
    # Use validators library to check email format
    if not validators.email(email):
        raise ValueError("Invalid email format")
    
    return email.strip().lower()


def validate_url(url: str) -> str:
    """
    Validate URL format
    """
    if not isinstance(url, str):
        raise ValueError("URL must be a string")
    
    if not validators.url(url):
        raise ValueError("Invalid URL format")
    
    return url


def validate_priority(priority: str) -> str:
    """
    Validate task priority
    """
    valid_priorities = ["low", "medium", "high", "urgent"]
    
    if not isinstance(priority, str):
        raise ValueError("Priority must be a string")
    
    priority_lower = priority.lower()
    
    if priority_lower not in valid_priorities:
        raise ValueError(f"Invalid priority. Valid options are: {', '.join(valid_priorities)}")
    
    return priority_lower


def validate_status(status: str) -> str:
    """
    Validate task status
    """
    valid_statuses = ["pending", "in_progress", "completed", "cancelled"]
    
    if not isinstance(status, str):
        raise ValueError("Status must be a string")
    
    status_lower = status.lower().replace(" ", "_")
    
    if status_lower not in valid_statuses:
        raise ValueError(f"Invalid status. Valid options are: {', '.join(valid_statuses)}")
    
    return status_lower


def validate_color_hex(color: str) -> str:
    """
    Validate color hex code
    """
    if not isinstance(color, str):
        raise ValueError("Color must be a string")
    
    # Check if it's a valid hex color code
    if not re.match(r'^#([A-Fa-f0-9]{6}|[A-Fa-f0-9]{3})$', color):
        raise ValueError("Invalid hex color code")
    
    return color.upper()


def validate_recurrence_frequency(frequency: str) -> str:
    """
    Validate recurrence frequency
    """
    valid_frequencies = ["daily", "weekly", "monthly", "yearly"]
    
    if not isinstance(frequency, str):
        raise ValueError("Frequency must be a string")
    
    frequency_lower = frequency.lower()
    
    if frequency_lower not in valid_frequencies:
        raise ValueError(f"Invalid frequency. Valid options are: {', '.join(valid_frequencies)}")
    
    return frequency_lower


def sanitize_json_payload(payload: Union[str, dict]) -> dict:
    """
    Sanitize JSON payload by removing potentially harmful content
    """
    import json
    
    if isinstance(payload, str):
        try:
            data = json.loads(payload)
        except json.JSONDecodeError:
            raise ValueError("Invalid JSON format")
    elif isinstance(payload, dict):
        data = payload
    else:
        raise ValueError("Payload must be a JSON string or dictionary")
    
    # Recursively sanitize the data
    def sanitize_recursive(obj):
        if isinstance(obj, str):
            return sanitize_text(obj)
        elif isinstance(obj, dict):
            return {key: sanitize_recursive(value) for key, value in obj.items()}
        elif isinstance(obj, list):
            return [sanitize_recursive(item) for item in obj]
        else:
            return obj
    
    return sanitize_recursive(data)


def validate_task_title(title: str) -> str:
    """
    Validate task title
    """
    if not isinstance(title, str):
        raise ValueError("Title must be a string")
    
    if not title.strip():
        raise ValueError("Title cannot be empty")
    
    if len(title) > 255:
        raise ValueError("Title exceeds maximum length of 255 characters")
    
    return sanitize_text(title, max_length=255)


def validate_tag_name(name: str) -> str:
    """
    Validate tag name
    """
    if not isinstance(name, str):
        raise ValueError("Tag name must be a string")
    
    if not name.strip():
        raise ValueError("Tag name cannot be empty")
    
    if len(name) > 50:
        raise ValueError("Tag name exceeds maximum length of 50 characters")
    
    return sanitize_text(name, max_length=50)
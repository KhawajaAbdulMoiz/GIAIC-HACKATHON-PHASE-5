import logging
import sys
from datetime import datetime
import os
from logging.handlers import RotatingFileHandler


def setup_logging(log_level: str = "INFO", log_file: str = None):
    """
    Set up logging configuration
    """
    # Create logger
    logger = logging.getLogger()
    logger.setLevel(getattr(logging, log_level.upper()))
    
    # Clear any existing handlers
    logger.handlers.clear()
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        # Create logs directory if it doesn't exist
        log_dir = os.path.dirname(log_file)
        if log_dir and not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        file_handler = RotatingFileHandler(
            log_file, 
            maxBytes=10*1024*1024,  # 10 MB
            backupCount=5
        )
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str = __name__):
    """
    Get a logger instance
    """
    return logging.getLogger(name)


def log_api_call(endpoint: str, method: str, user_id: str = None, duration: float = None):
    """
    Log API call information
    """
    logger = get_logger("api")
    extra_info = f" | User: {user_id}" if user_id else ""
    extra_info += f" | Duration: {duration:.2f}s" if duration else ""
    
    logger.info(f"API Call: {method} {endpoint}{extra_info}")


def log_database_operation(operation: str, table: str, duration: float = None, success: bool = True):
    """
    Log database operation information
    """
    logger = get_logger("database")
    status = "SUCCESS" if success else "FAILED"
    duration_str = f" | Duration: {duration:.2f}s" if duration else ""
    
    logger.info(f"DB Operation: {operation} on {table} | Status: {status}{duration_str}")


def log_event_processing(event_type: str, topic: str, success: bool = True):
    """
    Log event processing information
    """
    logger = get_logger("events")
    status = "SUCCESS" if success else "FAILED"
    
    logger.info(f"Event Processing: {event_type} from {topic} | Status: {status}")


# Initialize logging
setup_logging(
    log_level=os.getenv("LOG_LEVEL", "INFO"),
    log_file=os.getenv("LOG_FILE", "logs/app.log")
)
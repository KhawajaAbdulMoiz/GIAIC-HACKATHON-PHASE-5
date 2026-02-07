from fastapi import Request, HTTPException
from fastapi.responses import JSONResponse
from typing import Callable, Awaitable
import traceback
import logging
from starlette.middleware.base import BaseHTTPMiddleware


# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ErrorHandlingMiddleware(BaseHTTPMiddleware):
    """
    Middleware to handle errors globally
    """
    
    async def dispatch(self, request: Request, call_next: Callable[[Request], Awaitable[any]]) -> any:
        try:
            response = await call_next(request)
            return response
        except HTTPException as e:
            # Log the HTTP exception
            logger.error(f"HTTPException: {e.status_code} - {e.detail}")
            
            # Return a JSON response for HTTP exceptions
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "error": "HTTP Error",
                    "status_code": e.status_code,
                    "message": str(e.detail)
                }
            )
        except Exception as e:
            # Log the full traceback for unexpected errors
            logger.error(f"Unexpected error: {str(e)}")
            logger.error(traceback.format_exc())
            
            # Return a generic error response for unexpected errors
            return JSONResponse(
                status_code=500,
                content={
                    "error": "Internal Server Error",
                    "status_code": 500,
                    "message": "An unexpected error occurred"
                }
            )


def handle_validation_error(exc):
    """
    Handle request validation errors
    """
    errors = []
    for error in exc.errors():
        errors.append({
            "loc": error["loc"],
            "msg": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=422,
        content={
            "error": "Validation Error",
            "status_code": 422,
            "details": errors
        }
    )


def log_request_info(request: Request):
    """
    Log information about incoming requests
    """
    logger.info(f"Request: {request.method} {request.url}")
    logger.debug(f"Headers: {request.headers}")
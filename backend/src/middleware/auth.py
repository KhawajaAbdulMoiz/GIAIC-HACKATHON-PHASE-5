from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
from datetime import datetime
import os
from typing import Dict, Optional
import json

# Get JWT secret from environment variable
JWT_SECRET = os.getenv("JWT_SECRET", "your-default-secret-key-change-in-production")

security = HTTPBearer()


def decode_token(token: str) -> Dict:
    """
    Decode JWT token and return payload
    """
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)) -> Dict:
    """
    Get current user from JWT token
    """
    token = credentials.credentials
    user_data = decode_token(token)
    
    # Verify that the token contains required user information
    if "user_id" not in user_data or "email" not in user_data:
        raise HTTPException(status_code=401, detail="Invalid token: missing user data")
    
    return user_data


def verify_user_ownership(request: Request, user_id: str) -> bool:
    """
    Verify that the authenticated user owns the requested resource
    """
    # Get user from request state (set by auth middleware)
    current_user = getattr(request.state, "current_user", None)
    
    if not current_user:
        return False
        
    # Check if the user_id in the request matches the authenticated user
    return current_user.get("user_id") == user_id


def auth_middleware(request: Request, call_next):
    """
    Authentication middleware to decode and attach user info to request
    """
    authorization = request.headers.get("Authorization")
    
    if authorization:
        try:
            # Extract token from "Bearer <token>" format
            token = authorization.replace("Bearer ", "")
            user_data = decode_token(token)
            
            # Attach user data to request state
            request.state.current_user = user_data
        except HTTPException:
            # If token is invalid, continue without attaching user data
            # The route handlers can then check for required authentication
            pass
    
    response = await call_next(request)
    return response
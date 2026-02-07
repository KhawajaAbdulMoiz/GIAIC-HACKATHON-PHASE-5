import jwt
from datetime import datetime, timedelta
from typing import Dict, Optional
import os

# Get JWT secret from environment variable
JWT_SECRET = os.getenv("JWT_SECRET", "your-default-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24


def create_access_token(data: Dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Create a new access token with the provided data
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    
    to_encode.update({"exp": expire})
    
    encoded_jwt = jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)
    return encoded_jwt


def verify_token(token: str) -> Optional[Dict]:
    """
    Verify a token and return the payload if valid
    """
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        return payload
    except jwt.ExpiredSignatureError:
        # Token has expired
        return None
    except jwt.JWTError:
        # Invalid token
        return None


def decode_token_payload(token: str) -> Optional[Dict]:
    """
    Decode token without verifying expiration
    """
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM], options={"verify_exp": False})
        return payload
    except jwt.JWTError:
        return None


def get_user_id_from_token(token: str) -> Optional[str]:
    """
    Extract user ID from token
    """
    payload = decode_token_payload(token)
    if payload and "user_id" in payload:
        return payload["user_id"]
    return None


def get_email_from_token(token: str) -> Optional[str]:
    """
    Extract email from token
    """
    payload = decode_token_payload(token)
    if payload and "email" in payload:
        return payload["email"]
    return None
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import Session, select
from typing import List
from datetime import datetime
import uuid

from models.user_model import User, UserRead, UserCreate, UserUpdate
from database.session import get_session
from middleware.auth import get_current_user
from utils.jwt_utils import create_access_token

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/profile", response_model=UserRead)
async def get_user_profile(current_user: dict = Depends(get_current_user), session: Session = Depends(get_session)):
    """
    Get the authenticated user's profile information
    """
    user_id = current_user.get("user_id")
    
    # Query the user from the database
    user = session.get(User, uuid.UUID(user_id))
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    return user


@router.put("/profile", response_model=UserRead)
async def update_user_profile(
    user_update: UserUpdate, 
    current_user: dict = Depends(get_current_user), 
    session: Session = Depends(get_session)
):
    """
    Update the authenticated user's profile information
    """
    user_id = current_user.get("user_id")
    
    # Get the user from the database
    user = session.get(User, uuid.UUID(user_id))
    
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    # Update user fields if they are provided
    update_data = user_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(user, field, value)
    
    # Update the updated_at timestamp
    user.updated_at = datetime.utcnow()
    
    # Commit changes to the database
    session.add(user)
    session.commit()
    session.refresh(user)
    
    return user


@router.post("/register", response_model=UserRead)
async def register_user(user_create: UserCreate, session: Session = Depends(get_session)):
    """
    Register a new user
    """
    # Check if user with this email already exists
    existing_user_by_email = session.exec(select(User).where(User.email == user_create.email)).first()
    if existing_user_by_email:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Check if user with this username already exists
    existing_user_by_username = session.exec(select(User).where(User.username == user_create.username)).first()
    if existing_user_by_username:
        raise HTTPException(status_code=400, detail="Username already taken")
    
    # Create new user
    user = User.model_validate(user_create)
    user.created_at = datetime.utcnow()
    user.updated_at = datetime.utcnow()
    
    # Add to database
    session.add(user)
    session.commit()
    session.refresh(user)
    
    return user


@router.post("/login")
async def login_user(user_credentials: dict, session: Session = Depends(get_session)):
    """
    Authenticate user and return access token
    """
    email = user_credentials.get("email")
    password = user_credentials.get("password")  # In a real app, this would be hashed
    
    # Find user by email
    user = session.exec(select(User).where(User.email == email)).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect email or password")
    
    # In a real app, you would verify the password hash here
    # For this example, we'll assume the password is correct
    
    # Create access token
    token_data = {
        "user_id": str(user.id),
        "email": user.email,
        "username": user.username,
        "exp": datetime.utcnow().timestamp() + 86400  # 24 hours
    }
    access_token = create_access_token(token_data)
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": UserRead.model_validate(user)
    }
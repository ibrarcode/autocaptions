from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.base import get_db
from app.db.models import User
from app.schemas.user import (
    UserCreate,
    UserResponse,
    TokenResponse,
    UserUpdate,
)
from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
)
from app.core.config import settings
from app.utils.exceptions import ValidationError, AuthenticationError, ConflictError
from app.core.logging import get_logger

router = APIRouter(prefix="/api/v1/auth", tags=["auth"])
logger = get_logger(__name__)


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: Session = Depends(get_db)):
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise ConflictError("Email already registered")

    existing_username = db.query(User).filter(User.username == user_data.username).first()
    if existing_username:
        raise ConflictError("Username already taken")

    # Create new user
    try:
        hashed_password = hash_password(user_data.password)
        user = User(
            email=user_data.email,
            username=user_data.username,
            password=hashed_password,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            is_active=True,
        )
        db.add(user)
        db.commit()
        db.refresh(user)

        # Generate tokens
        access_token = create_access_token(user.id)
        refresh_token = create_refresh_token(user.id)

        logger.info(f"User registered: {user.email}")
        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer",
        }
    except Exception as e:
        db.rollback()
        logger.error(f"Registration error: {e}")
        raise ValidationError(f"Registration failed: {str(e)}")


@router.post("/login", response_model=TokenResponse)
async def login(user_data: UserCreate, db: Session = Depends(get_db)):
    """Login user"""
    user = db.query(User).filter(User.email == user_data.email).first()
    
    if not user or not verify_password(user_data.password, user.password):
        raise AuthenticationError("Invalid email or password")

    if not user.is_active:
        raise AuthenticationError("User account is disabled")

    # Generate tokens
    access_token = create_access_token(user.id)
    refresh_token = create_refresh_token(user.id)

    logger.info(f"User logged in: {user.email}")
    return {
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
    }


@router.get("/me", response_model=UserResponse)
async def get_profile(
    current_user: User = Depends(get_current_user),
) -> UserResponse:
    """Get current user profile"""
    return UserResponse.from_orm(current_user)


@router.patch("/me", response_model=UserResponse)
async def update_profile(
    user_update: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> UserResponse:
    """Update current user profile"""
    try:
        if user_update.first_name is not None:
            current_user.first_name = user_update.first_name
        if user_update.last_name is not None:
            current_user.last_name = user_update.last_name

        db.add(current_user)
        db.commit()
        db.refresh(current_user)

        logger.info(f"User profile updated: {current_user.email}")
        return UserResponse.from_orm(current_user)
    except Exception as e:
        db.rollback()
        logger.error(f"Profile update error: {e}")
        raise ValidationError(f"Profile update failed: {str(e)}")


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(token: str):
    """Refresh access token using refresh token"""
    # This would decode and validate the refresh token
    # then return new access token
    # For now, simplified implementation
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="Refresh token implementation pending",
    )


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Dependency to get current authenticated user"""
    from app.core.security import decode_token
    from datetime import datetime
    
    try:
        payload = decode_token(token)
        user_id = payload.get("sub")
        
        if not user_id:
            raise AuthenticationError("Invalid token")
        
        user = db.query(User).filter(User.id == user_id).first()
        if not user:
            raise AuthenticationError("User not found")
        
        if not user.is_active:
            raise AuthenticationError("User is inactive")
        
        return user
    except Exception as e:
        raise AuthenticationError(f"Authentication failed: {str(e)}")


from fastapi.security import HTTPBearer

oauth2_scheme = HTTPBearer()

"""Authentication API endpoints."""
from fastapi import APIRouter, HTTPException, Depends, status

from app.auth.models import User
from app.auth.schemas import (
    UserCreate,
    UserLogin,
    UserUpdate,
    PasswordChange,
    Token,
    UserResponse,
)
from app.auth.service import AuthService
from app.core.config import settings
from app.core.security import create_access_token, get_current_user

router = APIRouter(prefix="/api/auth", tags=["Authentication"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register new user",
)
async def register(data: UserCreate):
    """
    Register a new user account.
    
    - **email**: Valid email address (must be unique)
    - **password**: At least 8 characters
    - **name**: Optional display name
    """
    try:
        user = await AuthService.register_user(data)
        return UserResponse(
            _id=str(user.id),
            email=user.email,
            name=user.name,
            is_active=user.is_active,
            created_at=user.created_at,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/login",
    response_model=Token,
    summary="Login to get access token",
)
async def login(data: UserLogin):
    """
    Authenticate with email and password to receive JWT token.
    """
    user = await AuthService.authenticate_user(data.email, data.password)
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": str(user.id)})
    
    return Token(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.post(
    "/refresh",
    response_model=Token,
    summary="Refresh access token",
)
async def refresh_token(current_user: User = Depends(get_current_user)):
    """
    Get a new access token using current valid token.
    """
    access_token = create_access_token(data={"sub": str(current_user.id)})
    
    return Token(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
    )


@router.get(
    "/me",
    response_model=UserResponse,
    summary="Get current user",
)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Get the currently authenticated user's profile.
    """
    return UserResponse(
        _id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        is_active=current_user.is_active,
        created_at=current_user.created_at,
    )


@router.put(
    "/me",
    response_model=UserResponse,
    summary="Update current user",
)
async def update_me(
    data: UserUpdate,
    current_user: User = Depends(get_current_user)
):
    """
    Update the currently authenticated user's profile.
    """
    updated_user = await AuthService.update_user(current_user, data)
    
    return UserResponse(
        _id=str(updated_user.id),
        email=updated_user.email,
        name=updated_user.name,
        is_active=updated_user.is_active,
        created_at=updated_user.created_at,
    )


@router.post(
    "/change-password",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Change password",
)
async def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user)
):
    """
    Change the current user's password.
    """
    try:
        await AuthService.change_password(current_user, data)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

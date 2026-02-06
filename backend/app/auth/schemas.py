"""Pydantic schemas for authentication."""
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, field_validator


class UserCreate(BaseModel):
    """Schema for user registration."""
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
    name: str | None = Field(default=None, max_length=100)
    
    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        """Validate password has minimum complexity."""
        if len(v) < 8:
            raise ValueError("Password must be at least 8 characters")
        return v


class UserLogin(BaseModel):
    """Schema for user login."""
    email: EmailStr
    password: str


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    name: str | None = Field(default=None, max_length=100)
    

class PasswordChange(BaseModel):
    """Schema for password change."""
    current_password: str
    new_password: str = Field(min_length=8, max_length=100)


class Token(BaseModel):
    """JWT token response."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int = Field(description="Token expiration in seconds")


class TokenPayload(BaseModel):
    """JWT token payload."""
    sub: str
    exp: datetime


class UserResponse(BaseModel):
    """User response schema (public data)."""
    id: str = Field(alias="_id")
    email: EmailStr
    name: str | None = None
    is_active: bool
    created_at: datetime
    
    class Config:
        populate_by_name = True
        from_attributes = True


class UserInDB(UserResponse):
    """User schema with hashed password (internal use)."""
    hashed_password: str

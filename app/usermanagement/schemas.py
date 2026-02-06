from pydantic import BaseModel, Field, EmailStr, field_validator
from datetime import datetime
from typing import Optional, Dict, Any
import re


class UserBase(BaseModel):
    """Base user schema with common fields."""
    email: EmailStr = Field(..., description="User email address")
    name: str = Field(..., min_length=1, max_length=100, description="User full name")


class UserCreate(UserBase):
    """Schema for creating a new user."""
    password: Optional[str] = Field(None, min_length=8, description="User password (min 8 characters)")
    role: str = Field(default="user", description="User role")
    sso_provider: Optional[str] = Field(None, description="SSO provider if applicable")
    sso_id: Optional[str] = Field(None, description="SSO provider user ID")
    
    @field_validator('role')
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed_roles = ['user', 'manager', 'admin', 'super_admin']
        if v not in allowed_roles:
            raise ValueError(f"Role must be one of: {', '.join(allowed_roles)}")
        return v
    
    @field_validator('email')
    @classmethod
    def validate_email_format(cls, v: str) -> str:
        # Additional email validation beyond EmailStr
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError("Invalid email format")
        return v.lower()


class UserUpdate(BaseModel):
    """Schema for updating user profile."""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="User full name")
    email: Optional[EmailStr] = Field(None, description="User email address")
    preferences: Optional[Dict[str, Any]] = Field(None, description="User preferences")
    
    @field_validator('email')
    @classmethod
    def validate_email_format(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return v
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, v):
            raise ValueError("Invalid email format")
        return v.lower()


class UserRoleUpdate(BaseModel):
    """Schema for updating user role (admin only)."""
    role: str = Field(..., description="New user role")
    
    @field_validator('role')
    @classmethod
    def validate_role(cls, v: str) -> str:
        allowed_roles = ['user', 'manager', 'admin', 'super_admin']
        if v not in allowed_roles:
            raise ValueError(f"Role must be one of: {', '.join(allowed_roles)}")
        return v


class AvatarUpload(BaseModel):
    """Schema for avatar upload response."""
    avatar_url: str = Field(..., description="URL to uploaded avatar")


class UserResponse(BaseModel):
    """Schema for user response."""
    id: str = Field(alias="_id", description="User ID")
    email: EmailStr = Field(..., description="User email address")
    name: str = Field(..., description="User full name")
    role: str = Field(..., description="User role")
    avatar_url: Optional[str] = Field(None, description="Avatar URL")
    status: str = Field(..., description="Account status")
    email_verified: bool = Field(..., description="Email verification status")
    two_factor_enabled: bool = Field(..., description="2FA status")
    sso_provider: Optional[str] = Field(None, description="SSO provider")
    preferences: Optional[Dict[str, Any]] = Field(default_factory=dict, description="User preferences")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")
    
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "_id": "507f1f77bcf86cd799439011",
                "email": "john.doe@example.com",
                "name": "John Doe",
                "role": "user",
                "avatar_url": "https://example.com/avatars/user123.jpg",
                "status": "active",
                "email_verified": True,
                "two_factor_enabled": False,
                "sso_provider": None,
                "preferences": {"theme": "light"},
                "created_at": "2024-01-01T00:00:00Z",
                "updated_at": "2024-01-01T00:00:00Z"
            }
        }


class UserListResponse(BaseModel):
    """Schema for paginated user list response."""
    users: list[UserResponse] = Field(..., description="List of users")
    total: int = Field(..., description="Total number of users")
    skip: int = Field(..., description="Number of users skipped")
    limit: int = Field(..., description="Maximum number of users returned")


class PermissionCheck(BaseModel):
    """Schema for permission validation."""
    user_id: str = Field(..., description="User ID")
    resource: str = Field(..., description="Resource being accessed")
    action: str = Field(..., description="Action being performed")
    resource_owner_id: Optional[str] = Field(None, description="Owner of the resource")
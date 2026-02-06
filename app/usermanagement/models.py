from beanie import Document, PydanticObjectId
from pydantic import Field, EmailStr
from datetime import datetime
from typing import Optional, Dict, Any


class User(Document):
    """User model for authentication and profile management."""
    
    email: EmailStr = Field(..., description="User email address", unique=True)
    password_hash: Optional[str] = Field(None, description="Hashed password")
    name: str = Field(..., description="User full name")
    role: str = Field(..., description="User role (user, manager, admin, super_admin)")
    avatar_url: Optional[str] = Field(None, description="URL to user avatar image")
    status: str = Field(default="active", description="User account status (active, inactive, suspended)")
    
    # Email verification
    email_verified: bool = Field(default=False, description="Whether email is verified")
    verification_token: Optional[str] = Field(None, description="Email verification token")
    verification_token_expires: Optional[datetime] = Field(None, description="Verification token expiry")
    
    # Password reset
    reset_token: Optional[str] = Field(None, description="Password reset token")
    reset_token_expires: Optional[datetime] = Field(None, description="Reset token expiry")
    
    # Account security
    failed_login_attempts: int = Field(default=0, description="Number of failed login attempts")
    locked_until: Optional[datetime] = Field(None, description="Account lock expiry time")
    
    # SSO
    sso_provider: Optional[str] = Field(None, description="SSO provider (google, microsoft, github)")
    sso_id: Optional[str] = Field(None, description="SSO provider user ID")
    
    # Two-factor authentication
    two_factor_enabled: bool = Field(default=False, description="Whether 2FA is enabled")
    two_factor_secret: Optional[str] = Field(None, description="2FA secret key")
    
    # User preferences
    preferences: Optional[Dict[str, Any]] = Field(default_factory=dict, description="User preferences and settings")
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    
    class Settings:
        name = "users"
        indexes = [
            "email",
            "role",
            "status",
            "sso_provider",
            "created_at"
        ]
    
    class Config:
        json_schema_extra = {
            "example": {
                "email": "john.doe@example.com",
                "name": "John Doe",
                "role": "user",
                "status": "active",
                "email_verified": True,
                "two_factor_enabled": False,
                "preferences": {
                    "theme": "light",
                    "notifications": True
                }
            }
        }
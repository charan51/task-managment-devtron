"""Authentication service with business logic."""
from datetime import datetime
from typing import Optional

from app.auth.models import User
from app.auth.schemas import UserCreate, UserUpdate, PasswordChange
from app.core.security import get_password_hash, verify_password


class AuthService:
    """Service class for authentication operations."""
    
    @staticmethod
    async def register_user(data: UserCreate) -> User:
        """
        Register a new user.
        
        Args:
            data: User creation data
            
        Returns:
            Created user
            
        Raises:
            ValueError: If email already exists
        """
        # Check if user exists
        existing = await User.find_one(User.email == data.email)
        if existing:
            raise ValueError("Email already registered")
        
        # Create user with hashed password
        user = User(
            email=data.email,
            hashed_password=get_password_hash(data.password),
            name=data.name,
        )
        await user.insert()
        
        return user
    
    @staticmethod
    async def authenticate_user(email: str, password: str) -> Optional[User]:
        """
        Authenticate user with email and password.
        
        Args:
            email: User email
            password: Plain text password
            
        Returns:
            User if authentication successful, None otherwise
        """
        user = await User.find_one(User.email == email)
        
        if not user:
            return None
        
        if not verify_password(password, user.hashed_password):
            return None
        
        if not user.is_active:
            return None
        
        return user
    
    @staticmethod
    async def get_user_by_email(email: str) -> Optional[User]:
        """Get user by email address."""
        return await User.find_one(User.email == email)
    
    @staticmethod
    async def get_user_by_id(user_id: str) -> Optional[User]:
        """Get user by ID."""
        return await User.get(user_id)
    
    @staticmethod
    async def update_user(user: User, data: UserUpdate) -> User:
        """Update user profile."""
        update_data = data.model_dump(exclude_unset=True)
        
        if update_data:
            update_data["updated_at"] = datetime.utcnow()
            await user.update({"$set": update_data})
        
        return user
    
    @staticmethod
    async def change_password(user: User, data: PasswordChange) -> bool:
        """
        Change user password.
        
        Returns:
            True if password changed successfully
            
        Raises:
            ValueError: If current password is incorrect
        """
        if not verify_password(data.current_password, user.hashed_password):
            raise ValueError("Current password is incorrect")
        
        user.hashed_password = get_password_hash(data.new_password)
        user.updated_at = datetime.utcnow()
        await user.save()
        
        return True
    
    @staticmethod
    async def deactivate_user(user: User) -> User:
        """Deactivate a user account."""
        user.is_active = False
        user.updated_at = datetime.utcnow()
        await user.save()
        return user

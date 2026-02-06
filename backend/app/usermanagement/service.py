from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from beanie import PydanticObjectId
import secrets
import os
import aiofiles
from pathlib import Path

from app.usermanagement.models import User
from app.usermanagement.schemas import (
    UserCreate,
    UserUpdate,
    UserRoleUpdate,
    PermissionCheck
)

# Cross-module imports for relationships
from app.taskmanagement.service import TaskService
from app.auditlog.service import AuditLogService
from app.notifications.service import NotificationService


class UserService:
    """Service layer for User management with RBAC and profile operations."""
    
    # Role hierarchy for permission checks
    ROLE_HIERARCHY = {
        'super_admin': 4,
        'admin': 3,
        'manager': 2,
        'user': 1
    }
    
    # Permission mappings for granular access control
    PERMISSIONS = {
        'super_admin': [
            'user.create', 'user.read', 'user.update', 'user.delete',
            'user.role.update', 'user.list.all', 'system.settings',
            'reports.view', 'audit.view', 'role.manage'
        ],
        'admin': [
            'user.create', 'user.read', 'user.update', 'user.list.all',
            'user.role.update', 'reports.view', 'audit.view'
        ],
        'manager': [
            'user.read', 'user.list.team', 'task.assign', 'task.manage.team'
        ],
        'user': [
            'user.read.self', 'user.update.self', 'task.create', 'task.read.own'
        ]
    }
    
    ALLOWED_AVATAR_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.gif'}
    MAX_AVATAR_SIZE = 5 * 1024 * 1024  # 5MB
    
    @staticmethod
    async def create(data: UserCreate, created_by_id: Optional[str] = None) -> User:
        """Create a new user with validation."""
        # Check if email already exists
        existing_user = await User.find_one(User.email == data.email)
        if existing_user:
            raise ValueError(f"User with email {data.email} already exists")
        
        # Validate SSO data consistency
        if data.sso_provider and not data.sso_id:
            raise ValueError("SSO ID required when SSO provider is specified")
        if data.sso_id and not data.sso_provider:
            raise ValueError("SSO provider required when SSO ID is specified")
        
        user_dict = data.model_dump(exclude={'password'})
        
        # Handle password hashing if provided
        if data.password:
            from app.core.security import get_password_hash
            user_dict['password_hash'] = get_password_hash(data.password)
        
        user = User(**user_dict)
        await user.insert()
        
        # Log user creation
        if created_by_id:
            await AuditLogService.log_action(
                user_id=created_by_id,
                action="user.created",
                resource_type="user",
                resource_id=str(user.id),
                details={"email": user.email, "role": user.role}
            )
        
        return user
    
    @staticmethod
    async def get_by_id(user_id: str) -> Optional[User]:
        """Get user by ID."""
        try:
            return await User.get(PydanticObjectId(user_id))
        except Exception:
            return None
    
    @staticmethod
    async def get_by_email(email: str) -> Optional[User]:
        """Get user by email address."""
        return await User.find_one(User.email == email.lower())
    
    @staticmethod
    async def get_all(
        skip: int = 0,
        limit: int = 100,
        role: Optional[str] = None,
        status: Optional[str] = None,
        search: Optional[str] = None
    ) -> tuple[List[User], int]:
        """Get all users with filtering and pagination."""
        query = User.find()
        
        # Apply filters
        if role:
            query = query.find(User.role == role)
        if status:
            query = query.find(User.status == status)
        if search:
            # Search in name and email
            query = query.find({
                "$or": [
                    {"name": {"$regex": search, "$options": "i"}},
                    {"email": {"$regex": search, "$options": "i"}}
                ]
            })
        
        # Get total count
        total = await query.count()
        
        # Apply pagination
        users = await query.skip(skip).limit(limit).to_list()
        
        return users, total
    
    @staticmethod
    async def update(user_id: str, data: UserUpdate, updated_by_id: Optional[str] = None) -> Optional[User]:
        """Update user profile with email change verification."""
        user = await UserService.get_by_id(user_id)
        if not user:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        
        # Handle email change - requires verification
        if 'email' in update_data and update_data['email'] != user.email:
            # Check if new email is already taken
            existing = await User.find_one(User.email == update_data['email'])
            if existing and str(existing.id) != user_id:
                raise ValueError("Email already in use by another user")
            
            # Generate verification token
            verification_token = secrets.token_urlsafe(32)
            update_data['verification_token'] = verification_token
            update_data['verification_token_expires'] = datetime.utcnow() + timedelta(hours=24)
            update_data['email_verified'] = False
            
            # Send verification email (trigger)
            await NotificationService.send_email_verification(
                user_id=user_id,
                email=update_data['email'],
                token=verification_token
            )
        
        # Update timestamp
        update_data['updated_at'] = datetime.utcnow()
        
        await user.update({"$set": update_data})
        
        # Log profile update
        if updated_by_id:
            await AuditLogService.log_action(
                user_id=updated_by_id,
                action="user.profile.updated",
                resource_type="user",
                resource_id=user_id,
                details={"fields_updated": list(update_data.keys())}
            )
        
        # Refresh user object
        return await UserService.get_by_id(user_id)
    
    @staticmethod
    async def update_role(
        user_id: str,
        role_data: UserRoleUpdate,
        updated_by_id: str
    ) -> Optional[User]:
        """Update user role with validation and notifications."""
        user = await UserService.get_by_id(user_id)
        if not user:
            return None
        
        # Get admin performing the change
        admin = await UserService.get_by_id(updated_by_id)
        if not admin:
            raise ValueError("Admin user not found")
        
        # Validate role transition
        old_role = user.role
        new_role = role_data.role
        
        # Prevent removing all admins
        if old_role in ['admin', 'super_admin'] and new_role not in ['admin', 'super_admin']:
            admin_count = await User.find(User.role.in_(['admin', 'super_admin'])).count()
            if admin_count <= 1:
                raise ValueError("Cannot remove the last admin user")
        
        # Prevent non-super-admins from creating super-admins
        if new_role == 'super_admin' and admin.role != 'super_admin':
            raise ValueError("Only super admins can assign super admin role")
        
        # Update role
        await user.update({
            "$set": {
                "role": new_role,
                "updated_at": datetime.utcnow()
            }
        })
        
        # Invalidate cached permissions (trigger)
        # This would integrate with a caching layer if implemented
        
        # Send notification to affected user
        await NotificationService.create_notification(
            user_id=user_id,
            title="Role Updated",
            message=f"Your role has been changed from {old_role} to {new_role}",
            notification_type="role_change"
        )
        
        # Log role change
        await AuditLogService.log_action(
            user_id=updated_by_id,
            action="user.role.updated",
            resource_type="user",
            resource_id=user_id,
            details={
                "old_role": old_role,
                "new_role": new_role,
                "changed_by": admin.email
            }
        )
        
        return await UserService.get_by_id(user_id)
    
    @staticmethod
    async def upload_avatar(
        user_id: str,
        file_content: bytes,
        filename: str,
        content_type: str
    ) -> str:
        """Upload and update user avatar with validation."""
        # Validate file size
        if len(file_content) > UserService.MAX_AVATAR_SIZE:
            raise ValueError(f"Avatar file size exceeds maximum of {UserService.MAX_AVATAR_SIZE / 1024 / 1024}MB")
        
        # Validate file extension
        file_ext = Path(filename).suffix.lower()
        if file_ext not in UserService.ALLOWED_AVATAR_EXTENSIONS:
            raise ValueError(f"Invalid file format. Allowed formats: {', '.join(UserService.ALLOWED_AVATAR_EXTENSIONS)}")
        
        # Validate content type
        allowed_content_types = ['image/jpeg', 'image/png', 'image/gif']
        if content_type not in allowed_content_types:
            raise ValueError(f"Invalid content type. Must be one of: {', '.join(allowed_content_types)}")
        
        # Generate unique filename
        unique_filename = f"{user_id}_{secrets.token_hex(8)}{file_ext}"
        
        # Create avatars directory if it doesn't exist
        avatar_dir = Path("uploads/avatars")
        avatar_dir.mkdir(parents=True, exist_ok=True)
        
        # Save file
        file_path = avatar_dir / unique_filename
        async with aiofiles.open(file_path, 'wb') as f:
            await f.write(file_content)
        
        # Generate URL (in production, this would be a CDN URL)
        avatar_url = f"/uploads/avatars/{unique_filename}"
        
        # Update user record
        user = await UserService.get_by_id(user_id)
        if user:
            # Delete old avatar file if exists
            if user.avatar_url and user.avatar_url.startswith("/uploads/avatars/"):
                old_file = Path(user.avatar_url.lstrip('/'))
                if old_file.exists():
                    old_file.unlink()
            
            await user.update({
                "$set": {
                    "avatar_url": avatar_url,
                    "updated_at": datetime.utcnow()
                }
            })
        
        return avatar_url
    
    @staticmethod
    async def delete(user_id: str, deleted_by_id: str) -> bool:
        """Delete user (soft delete by setting status to inactive)."""
        user = await UserService.get_by_id(user_id)
        if not user:
            return False
        
        # Prevent deleting the last admin
        if user.role in ['admin', 'super_admin']:
            admin_count = await User.find(User.role.in_(['admin', 'super_admin'])).count()
            if admin_count <= 1:
                raise ValueError("Cannot delete the last admin user")
        
        # Soft delete
        await user.update({
            "$set": {
                "status": "inactive",
                "updated_at": datetime.utcnow()
            }
        })
        
        # Log deletion
        await AuditLogService.log_action(
            user_id=deleted_by_id,
            action="user.deleted",
            resource_type="user",
            resource_id=user_id,
            details={"email": user.email}
        )
        
        return True
    
    @staticmethod
    def check_permission(user: User, permission: str) -> bool:
        """Check if user has specific permission based on role."""
        user_permissions = UserService.PERMISSIONS.get(user.role, [])
        return permission in user_permissions
    
    @staticmethod
    def validate_access(
        user: User,
        resource: str,
        action: str,
        resource_owner_id: Optional[str] = None
    ) -> bool:
        """Validate user access to resource with data ownership check."""
        # Super admin has access to everything
        if user.role == 'super_admin':
            return True
        
        # Check role-based permissions
        permission = f"{resource}.{action}"
        if UserService.check_permission(user, permission):
            return True
        
        # Check data ownership for self-access permissions
        if resource_owner_id and str(user.id) == resource_owner_id:
            self_permission = f"{resource}.{action}.self"
            if UserService.check_permission(user, self_permission):
                return True
        
        # Manager can access team resources
        if user.role == 'manager' and action in ['read', 'update']:
            team_permission = f"{resource}.{action}.team"
            if UserService.check_permission(user, team_permission):
                # In production, verify resource belongs to manager's team
                return True
        
        return False
    
    @staticmethod
    async def get_user_statistics(user_id: str) -> Dict[str, Any]:
        """Get user statistics including tasks and activity."""
        user = await UserService.get_by_id(user_id)
        if not user:
            return {}
        
        # Get task statistics
        created_tasks = await TaskService.get_by_creator(user_id)
        assigned_tasks = await TaskService.get_by_assignee(user_id)
        
        # Get recent audit logs
        recent_activity = await AuditLogService.get_by_user(
            user_id=user_id,
            limit=10
        )
        
        return {
            "user_id": user_id,
            "tasks_created": len(created_tasks),
            "tasks_assigned": len(assigned_tasks),
            "recent_activity_count": len(recent_activity),
            "account_age_days": (datetime.utcnow() - user.created_at).days,
            "email_verified": user.email_verified,
            "two_factor_enabled": user.two_factor_enabled
        }
    
    # Helper methods for relationship queries
    
    @staticmethod
    async def get_tasks_created_by_user(user_id: str) -> list:
        """Get all tasks created by user."""
        return await TaskService.get_by_creator(user_id)
    
    @staticmethod
    async def get_tasks_assigned_to_user(user_id: str) -> list:
        """Get all tasks assigned to user."""
        return await TaskService.get_by_assignee(user_id)
    
    @staticmethod
    async def get_notifications_for_user(user_id: str, unread_only: bool = False) -> list:
        """Get notifications for user."""
        return await NotificationService.get_by_user(user_id, unread_only=unread_only)
    
    @staticmethod
    async def get_audit_logs_for_user(user_id: str, limit: int = 50) -> list:
        """Get audit logs for user actions."""
        return await AuditLogService.get_by_user(user_id, limit=limit)
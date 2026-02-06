from fastapi import APIRouter, HTTPException, Depends, Query, UploadFile, File, status
from typing import Optional, List

from app.core.security import get_current_user, require_role
from app.usermanagement.models import User
from app.usermanagement.schemas import (
    UserCreate,
    UserUpdate,
    UserRoleUpdate,
    UserResponse,
    UserListResponse,
    AvatarUpload
)
from app.usermanagement.service import UserService

router = APIRouter(prefix="/api/users", tags=["User Management"])


@router.get("/me", response_model=UserResponse, summary="Get current user profile")
async def get_current_user_profile(
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """Get the current authenticated user's profile with all details."""
    return UserResponse(
        _id=str(current_user.id),
        email=current_user.email,
        name=current_user.name,
        role=current_user.role,
        avatar_url=current_user.avatar_url,
        status=current_user.status,
        email_verified=current_user.email_verified,
        two_factor_enabled=current_user.two_factor_enabled,
        sso_provider=current_user.sso_provider,
        preferences=current_user.preferences or {},
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )


@router.put("/me", response_model=UserResponse, summary="Update current user profile")
async def update_current_user_profile(
    data: UserUpdate,
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Update the current user's profile.
    
    - **name**: Update display name
    - **email**: Update email (requires verification)
    - **preferences**: Update user preferences
    
    Email changes trigger verification email and set email_verified to False.
    """
    try:
        updated_user = await UserService.update(
            user_id=str(current_user.id),
            data=data,
            updated_by_id=str(current_user.id)
        )
        
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            _id=str(updated_user.id),
            email=updated_user.email,
            name=updated_user.name,
            role=updated_user.role,
            avatar_url=updated_user.avatar_url,
            status=updated_user.status,
            email_verified=updated_user.email_verified,
            two_factor_enabled=updated_user.two_factor_enabled,
            sso_provider=updated_user.sso_provider,
            preferences=updated_user.preferences or {},
            created_at=updated_user.created_at,
            updated_at=updated_user.updated_at
        )
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post(
    "/me/avatar",
    response_model=AvatarUpload,
    status_code=status.HTTP_201_CREATED,
    summary="Upload user avatar"
)
async def upload_user_avatar(
    file: UploadFile = File(..., description="Avatar image file (JPG, PNG, GIF, max 5MB)"),
    current_user: User = Depends(get_current_user)
) -> AvatarUpload:
    """
    Upload or update user avatar image.
    
    - **Accepted formats**: JPG, JPEG, PNG, GIF
    - **Maximum size**: 5MB
    - **Returns**: URL to the uploaded avatar
    """
    try:
        # Read file content
        file_content = await file.read()
        
        # Upload avatar
        avatar_url = await UserService.upload_avatar(
            user_id=str(current_user.id),
            file_content=file_content,
            filename=file.filename or "avatar.jpg",
            content_type=file.content_type or "image/jpeg"
        )
        
        return AvatarUpload(avatar_url=avatar_url)
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to upload avatar: {str(e)}"
        )


@router.get(
    "/",
    response_model=UserListResponse,
    summary="List all users",
    dependencies=[Depends(require_role(["admin", "super_admin"]))]
)
async def list_users(
    skip: int = Query(0, ge=0, description="Number of users to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of users to return"),
    role: Optional[str] = Query(None, description="Filter by role"),
    status: Optional[str] = Query(None, description="Filter by status"),
    search: Optional[str] = Query(None, description="Search in name and email"),
    current_user: User = Depends(get_current_user)
) -> UserListResponse:
    """
    List all users with filtering and pagination (Admin only).
    
    - **skip**: Pagination offset
    - **limit**: Number of results per page
    - **role**: Filter by user role
    - **status**: Filter by account status
    - **search**: Search in name and email fields
    """
    users, total = await UserService.get_all(
        skip=skip,
        limit=limit,
        role=role,
        status=status,
        search=search
    )
    
    user_responses = [
        UserResponse(
            _id=str(user.id),
            email=user.email,
            name=user.name,
            role=user.role,
            avatar_url=user.avatar_url,
            status=user.status,
            email_verified=user.email_verified,
            two_factor_enabled=user.two_factor_enabled,
            sso_provider=user.sso_provider,
            preferences=user.preferences or {},
            created_at=user.created_at,
            updated_at=user.updated_at
        )
        for user in users
    ]
    
    return UserListResponse(
        users=user_responses,
        total=total,
        skip=skip,
        limit=limit
    )


@router.get(
    "/{user_id}",
    response_model=UserResponse,
    summary="Get user by ID"
)
async def get_user(
    user_id: str,
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Get user details by ID.
    
    - Users can view their own profile
    - Admins can view any user profile
    - Managers can view team member profiles
    """
    # Validate access
    if not UserService.validate_access(
        user=current_user,
        resource="user",
        action="read",
        resource_owner_id=user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this user"
        )
    
    user = await UserService.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return UserResponse(
        _id=str(user.id),
        email=user.email,
        name=user.name,
        role=user.role,
        avatar_url=user.avatar_url,
        status=user.status,
        email_verified=user.email_verified,
        two_factor_enabled=user.two_factor_enabled,
        sso_provider=user.sso_provider,
        preferences=user.preferences or {},
        created_at=user.created_at,
        updated_at=user.updated_at
    )


@router.put(
    "/{user_id}/role",
    response_model=UserResponse,
    summary="Update user role",
    dependencies=[Depends(require_role(["admin", "super_admin"]))]
)
async def update_user_role(
    user_id: str,
    role_data: UserRoleUpdate,
    current_user: User = Depends(get_current_user)
) -> UserResponse:
    """
    Update user role (Admin only).
    
    - **role**: New role to assign (user, manager, admin, super_admin)
    
    Restrictions:
    - Cannot remove the last admin
    - Only super_admin can assign super_admin role
    - Sends notification to affected user
    - Invalidates cached permissions
    """
    try:
        updated_user = await UserService.update_role(
            user_id=user_id,
            role_data=role_data,
            updated_by_id=str(current_user.id)
        )
        
        if not updated_user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return UserResponse(
            _id=str(updated_user.id),
            email=updated_user.email,
            name=updated_user.name,
            role=updated_user.role,
            avatar_url=updated_user.avatar_url,
            status=updated_user.status,
            email_verified=updated_user.email_verified,
            two_factor_enabled=updated_user.two_factor_enabled,
            sso_provider=updated_user.sso_provider,
            preferences=updated_user.preferences or {},
            created_at=updated_user.created_at,
            updated_at=updated_user.updated_at
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get(
    "/{user_id}/statistics",
    summary="Get user statistics"
)
async def get_user_statistics(
    user_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get user statistics including tasks and activity.
    
    Returns:
    - Tasks created count
    - Tasks assigned count
    - Recent activity count
    - Account age
    - Verification status
    """
    # Validate access
    if not UserService.validate_access(
        user=current_user,
        resource="user",
        action="read",
        resource_owner_id=user_id
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to view this user's statistics"
        )
    
    stats = await UserService.get_user_statistics(user_id)
    if not stats:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return stats


@router.delete(
    "/{user_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete user",
    dependencies=[Depends(require_role(["admin", "super_admin"]))]
)
async def delete_user(
    user_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Delete user (soft delete - sets status to inactive).
    
    Restrictions:
    - Cannot delete the last admin
    - Logs deletion action
    """
    try:
        success = await UserService.delete(
            user_id=user_id,
            deleted_by_id=str(current_user.id)
        )
        
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
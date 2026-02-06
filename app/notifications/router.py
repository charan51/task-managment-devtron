from fastapi import APIRouter, HTTPException, Depends, Query, status
from typing import Optional

from app.notifications.schemas import (
    NotificationCreate,
    NotificationUpdate,
    NotificationResponse,
    BulkNotificationUpdate,
    NotificationStats,
    NotificationSearchParams
)
from app.notifications.service import NotificationService
from app.core.security import get_current_user
from app.auth.models import User

router = APIRouter(prefix="/api/notifications", tags=["Notifications"])


@router.post("/", response_model=NotificationResponse, status_code=status.HTTP_201_CREATED)
async def create_notification(
    data: NotificationCreate,
    current_user: User = Depends(get_current_user)
):
    """Create a new notification.
    
    Requires authentication.
    Validates user and task references exist.
    """
    try:
        notification = await NotificationService.create(data)
        return NotificationResponse(
            _id=str(notification.id),
            user_id=str(notification.user_id),
            type=notification.type,
            task_id=str(notification.task_id) if notification.task_id else None,
            title=notification.title,
            message=notification.message,
            read=notification.read,
            read_at=notification.read_at,
            is_deleted=notification.is_deleted,
            created_at=notification.created_at,
            updated_at=notification.updated_at,
            icon=notification.icon,
            priority=notification.priority,
            action_url=notification.action_url
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/", response_model=list[NotificationResponse])
async def list_notifications(
    skip: int = Query(0, ge=0, description="Number of records to skip"),
    limit: int = Query(20, ge=1, le=100, description="Number of records to return"),
    include_deleted: bool = Query(False, description="Include soft-deleted notifications"),
    current_user: User = Depends(get_current_user)
):
    """Get all notifications for current user.
    
    Returns notifications in reverse chronological order (newest first).
    Implements pagination with default 20 per page.
    Excludes soft-deleted notifications by default.
    
    Implements:
    - Notification Center: Display all notifications in reverse chronological order
    - Display all notifications in centralized notification center
    - Query notifications ordered by created_at DESC
    """
    try:
        notifications = await NotificationService.get_user_notifications(
            user_id=str(current_user.id),
            skip=skip,
            limit=limit,
            include_deleted=include_deleted
        )
        
        return [
            NotificationResponse(
                _id=str(n.id),
                user_id=str(n.user_id),
                type=n.type,
                task_id=str(n.task_id) if n.task_id else None,
                title=n.title,
                message=n.message,
                read=n.read,
                read_at=n.read_at,
                is_deleted=n.is_deleted,
                created_at=n.created_at,
                updated_at=n.updated_at,
                icon=n.icon,
                priority=n.priority,
                action_url=n.action_url
            )
            for n in notifications
        ]
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/unread-count", response_model=dict)
async def get_unread_count(
    current_user: User = Depends(get_current_user)
):
    """Get count of unread notifications for current user.
    
    Used for badge display in UI.
    Updates unread badge count after bulk actions.
    """
    try:
        count = await NotificationService.get_unread_count(str(current_user.id))
        return {"unread_count": count}
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/stats", response_model=NotificationStats)
async def get_notification_stats(
    current_user: User = Depends(get_current_user)
):
    """Get notification statistics for current user.
    
    Returns counts by type, priority, and read status.
    """
    try:
        stats = await NotificationService.get_statistics(str(current_user.id))
        return stats
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/search", response_model=list[NotificationResponse])
async def search_notifications(
    query: Optional[str] = Query(None, description="Search query"),
    type: Optional[str] = Query(None, description="Filter by type"),
    read: Optional[bool] = Query(None, description="Filter by read status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user)
):
    """Search notifications with filters.
    
    Implements:
    - Search notifications in notification center
    - Search across notification title, description, and task details
    - Show 'No results found' message when search yields no matches (handled in UI)
    """
    try:
        search_params = NotificationSearchParams(
            query=query,
            type=type,
            read=read,
            priority=priority,
            skip=skip,
            limit=limit
        )
        
        notifications = await NotificationService.search_notifications(
            user_id=str(current_user.id),
            params=search_params
        )
        
        return [
            NotificationResponse(
                _id=str(n.id),
                user_id=str(n.user_id),
                type=n.type,
                task_id=str(n.task_id) if n.task_id else None,
                title=n.title,
                message=n.message,
                read=n.read,
                read_at=n.read_at,
                is_deleted=n.is_deleted,
                created_at=n.created_at,
                updated_at=n.updated_at,
                icon=n.icon,
                priority=n.priority,
                action_url=n.action_url
            )
            for n in notifications
        ]
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/{notification_id}", response_model=NotificationResponse)
async def get_notification(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get a specific notification by ID.
    
    Validates notification belongs to current user.
    """
    try:
        notification = await NotificationService.get_by_id(notification_id)
        if not notification:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        
        # Verify notification belongs to current user
        if str(notification.user_id) != str(current_user.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        
        return NotificationResponse(
            _id=str(notification.id),
            user_id=str(notification.user_id),
            type=notification.type,
            task_id=str(notification.task_id) if notification.task_id else None,
            title=notification.title,
            message=notification.message,
            read=notification.read,
            read_at=notification.read_at,
            is_deleted=notification.is_deleted,
            created_at=notification.created_at,
            updated_at=notification.updated_at,
            icon=notification.icon,
            priority=notification.priority,
            action_url=notification.action_url
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.put("/{notification_id}/read", response_model=NotificationResponse)
async def mark_notification_as_read(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    """Mark a notification as read.
    
    Implements:
    - Mark notifications as read/unread
    - Update is_read timestamp when notification is marked as read
    """
    try:
        notification = await NotificationService.get_by_id(notification_id)
        if not notification:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        
        # Verify notification belongs to current user
        if str(notification.user_id) != str(current_user.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        
        notification = await NotificationService.mark_as_read(notification_id)
        
        return NotificationResponse(
            _id=str(notification.id),
            user_id=str(notification.user_id),
            type=notification.type,
            task_id=str(notification.task_id) if notification.task_id else None,
            title=notification.title,
            message=notification.message,
            read=notification.read,
            read_at=notification.read_at,
            is_deleted=notification.is_deleted,
            created_at=notification.created_at,
            updated_at=notification.updated_at,
            icon=notification.icon,
            priority=notification.priority,
            action_url=notification.action_url
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.put("/{notification_id}/unread", response_model=NotificationResponse)
async def mark_notification_as_unread(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    """Mark a notification as unread."""
    try:
        notification = await NotificationService.get_by_id(notification_id)
        if not notification:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        
        # Verify notification belongs to current user
        if str(notification.user_id) != str(current_user.id):
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Access denied")
        
        notification = await NotificationService.mark_as_unread(notification_id)
        
        return NotificationResponse(
            _id=str(notification.id),
            user_id=str(notification.user_id),
            type=notification.type,
            task_id=str(notification.task_id) if notification.task_id else None,
            title=notification.title,
            message=notification.message,
            read=notification.read,
            read_at=notification.read_at,
            is_deleted=notification.is_deleted,
            created_at=notification.created_at,
            updated_at=notification.updated_at,
            icon=notification.icon,
            priority=notification.priority,
            action_url=notification.action_url
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.put("/read-all", response_model=dict)
async def mark_all_as_read(
    current_user: User = Depends(get_current_user)
):
    """Mark all notifications as read for current user.
    
    Implements:
    - Mark all notifications as read
    - Update unread badge count after bulk actions
    """
    try:
        count = await NotificationService.mark_all_as_read(str(current_user.id))
        return {
            "message": f"Marked {count} notifications as read",
            "count": count
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.put("/bulk-update", response_model=dict)
async def bulk_update_notifications(
    data: BulkNotificationUpdate,
    current_user: User = Depends(get_current_user)
):
    """Bulk update notifications.
    
    Implements:
    - Perform bulk actions on multiple notifications
    - Batch API calls to handle multiple notifications efficiently
    - Update UI immediately after bulk action
    - Show success/error toast notification (handled in UI)
    """
    try:
        count = await NotificationService.bulk_update(data, str(current_user.id))
        return {
            "message": f"Updated {count} notifications",
            "count": count
        }
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: str,
    current_user: User = Depends(get_current_user)
):
    """Soft delete a notification.
    
    Implements:
    - Implement soft delete for notifications (is_deleted flag)
    - Show confirmation dialog before bulk delete (handled in UI)
    """
    try:
        success = await NotificationService.soft_delete(notification_id, str(current_user.id))
        if not success:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
        return None
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.delete("/clear-all", response_model=dict)
async def clear_all_notifications(
    current_user: User = Depends(get_current_user)
):
    """Clear all notifications for current user (soft delete).
    
    Implements:
    - Add 'Clear all' button for bulk deletion of old notifications
    - Show confirmation dialog before bulk delete (handled in UI)
    """
    try:
        count = await NotificationService.clear_all(str(current_user.id))
        return {
            "message": f"Cleared {count} notifications",
            "count": count
        }
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))


@router.get("/by-task/{task_id}", response_model=list[NotificationResponse])
async def get_notifications_by_task(
    task_id: str,
    current_user: User = Depends(get_current_user)
):
    """Get all notifications for a specific task.
    
    Useful for viewing notification history related to a task.
    """
    try:
        notifications = await NotificationService.get_by_task_id(task_id)
        
        # Filter to only show notifications for current user
        user_notifications = [
            n for n in notifications
            if str(n.user_id) == str(current_user.id)
        ]
        
        return [
            NotificationResponse(
                _id=str(n.id),
                user_id=str(n.user_id),
                type=n.type,
                task_id=str(n.task_id) if n.task_id else None,
                title=n.title,
                message=n.message,
                read=n.read,
                read_at=n.read_at,
                is_deleted=n.is_deleted,
                created_at=n.created_at,
                updated_at=n.updated_at,
                icon=n.icon,
                priority=n.priority,
                action_url=n.action_url
            )
            for n in user_notifications
        ]
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=str(e))
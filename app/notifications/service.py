from typing import Optional
from datetime import datetime
from beanie import PydanticObjectId
from beanie.operators import In, RegEx, And, Or

from app.notifications.models import Notification
from app.notifications.schemas import (
    NotificationCreate,
    NotificationUpdate,
    BulkNotificationUpdate,
    NotificationStats,
    NotificationSearchParams
)

# Cross-module imports for validation
from app.auth.models import User
from app.taskmanagement.models import Task


class NotificationService:
    """Service layer for notification operations with business logic."""
    
    @staticmethod
    async def create(data: NotificationCreate) -> Notification:
        """Create a new notification with validation.
        
        Validates:
        - User exists
        - Task exists (if task_id provided)
        """
        # Validate user exists
        user = await User.get(data.user_id)
        if not user:
            raise ValueError(f"User {data.user_id} not found")
        
        # Validate task exists if task_id provided
        if data.task_id:
            task = await Task.get(data.task_id)
            if not task:
                raise ValueError(f"Task {data.task_id} not found")
        
        # Set icon based on type if not provided
        icon = data.icon
        if not icon:
            icon_map = {
                'task_assigned': 'assignment',
                'task_completed': 'check_circle',
                'task_due': 'schedule',
                'status_changed': 'update',
                'system': 'info',
                'reminder': 'notifications'
            }
            icon = icon_map.get(data.type, 'notification')
        
        notification = Notification(
            user_id=PydanticObjectId(data.user_id),
            type=data.type,
            task_id=PydanticObjectId(data.task_id) if data.task_id else None,
            title=data.title,
            message=data.message,
            icon=icon,
            priority=data.priority,
            action_url=data.action_url,
            read=False,
            is_deleted=False
        )
        
        await notification.insert()
        return notification
    
    @staticmethod
    async def get_by_id(notification_id: str) -> Optional[Notification]:
        """Get notification by ID."""
        return await Notification.get(notification_id)
    
    @staticmethod
    async def get_user_notifications(
        user_id: str,
        skip: int = 0,
        limit: int = 20,
        include_deleted: bool = False
    ) -> list[Notification]:
        """Get all notifications for a user in reverse chronological order.
        
        Returns notifications ordered by created_at DESC (newest first).
        Excludes soft-deleted notifications by default.
        Implements pagination with default 20 per page.
        """
        query = Notification.find(
            Notification.user_id == PydanticObjectId(user_id)
        )
        
        if not include_deleted:
            query = query.find(Notification.is_deleted == False)
        
        return await query.sort(-Notification.created_at).skip(skip).limit(limit).to_list()
    
    @staticmethod
    async def get_unread_count(user_id: str) -> int:
        """Get count of unread notifications for a user."""
        return await Notification.find(
            Notification.user_id == PydanticObjectId(user_id),
            Notification.read == False,
            Notification.is_deleted == False
        ).count()
    
    @staticmethod
    async def mark_as_read(notification_id: str) -> Optional[Notification]:
        """Mark a notification as read with timestamp."""
        notification = await Notification.get(notification_id)
        if notification:
            notification.read = True
            notification.read_at = datetime.utcnow()
            notification.updated_at = datetime.utcnow()
            await notification.save()
        return notification
    
    @staticmethod
    async def mark_as_unread(notification_id: str) -> Optional[Notification]:
        """Mark a notification as unread."""
        notification = await Notification.get(notification_id)
        if notification:
            notification.read = False
            notification.read_at = None
            notification.updated_at = datetime.utcnow()
            await notification.save()
        return notification
    
    @staticmethod
    async def mark_all_as_read(user_id: str) -> int:
        """Mark all unread notifications as read for a user.
        
        Returns count of notifications updated.
        Updates unread badge count after bulk action.
        """
        notifications = await Notification.find(
            Notification.user_id == PydanticObjectId(user_id),
            Notification.read == False,
            Notification.is_deleted == False
        ).to_list()
        
        count = 0
        now = datetime.utcnow()
        for notification in notifications:
            notification.read = True
            notification.read_at = now
            notification.updated_at = now
            await notification.save()
            count += 1
        
        return count
    
    @staticmethod
    async def bulk_update(data: BulkNotificationUpdate, user_id: str) -> int:
        """Bulk update notifications.
        
        Supports:
        - Bulk mark as read/unread
        - Bulk soft delete
        Updates UI immediately after bulk action.
        Returns count of notifications updated.
        """
        # Validate all notifications belong to the user
        notification_ids = [PydanticObjectId(nid) for nid in data.notification_ids]
        notifications = await Notification.find(
            In(Notification.id, notification_ids),
            Notification.user_id == PydanticObjectId(user_id)
        ).to_list()
        
        if len(notifications) != len(data.notification_ids):
            raise ValueError("Some notifications not found or don't belong to user")
        
        count = 0
        now = datetime.utcnow()
        
        for notification in notifications:
            updated = False
            
            if data.read is not None:
                notification.read = data.read
                notification.read_at = now if data.read else None
                updated = True
            
            if data.is_deleted is not None:
                notification.is_deleted = data.is_deleted
                updated = True
            
            if updated:
                notification.updated_at = now
                await notification.save()
                count += 1
        
        return count
    
    @staticmethod
    async def soft_delete(notification_id: str, user_id: str) -> bool:
        """Soft delete a notification.
        
        Implements soft delete with is_deleted flag.
        Validates notification belongs to user.
        """
        notification = await Notification.find_one(
            Notification.id == PydanticObjectId(notification_id),
            Notification.user_id == PydanticObjectId(user_id)
        )
        
        if notification:
            notification.is_deleted = True
            notification.updated_at = datetime.utcnow()
            await notification.save()
            return True
        return False
    
    @staticmethod
    async def clear_all(user_id: str) -> int:
        """Clear all notifications for a user (soft delete).
        
        Implements 'Clear all' button for bulk deletion.
        Shows confirmation dialog before execution (handled in router).
        Returns count of notifications cleared.
        """
        notifications = await Notification.find(
            Notification.user_id == PydanticObjectId(user_id),
            Notification.is_deleted == False
        ).to_list()
        
        count = 0
        now = datetime.utcnow()
        for notification in notifications:
            notification.is_deleted = True
            notification.updated_at = now
            await notification.save()
            count += 1
        
        return count
    
    @staticmethod
    async def search_notifications(
        user_id: str,
        params: NotificationSearchParams
    ) -> list[Notification]:
        """Search notifications with filters.
        
        Searches across:
        - Notification title
        - Notification message
        - Task details (if task_id present)
        
        Supports filters:
        - Type
        - Read status
        - Priority
        - Date range
        """
        conditions = [
            Notification.user_id == PydanticObjectId(user_id),
            Notification.is_deleted == False
        ]
        
        # Text search across title and message
        if params.query:
            search_pattern = RegEx(pattern=params.query, options="i")
            conditions.append(
                Or(
                    Notification.title == search_pattern,
                    Notification.message == search_pattern
                )
            )
        
        # Filter by type
        if params.type:
            conditions.append(Notification.type == params.type)
        
        # Filter by read status
        if params.read is not None:
            conditions.append(Notification.read == params.read)
        
        # Filter by priority
        if params.priority:
            conditions.append(Notification.priority == params.priority)
        
        # Filter by date range
        if params.from_date:
            conditions.append(Notification.created_at >= params.from_date)
        if params.to_date:
            conditions.append(Notification.created_at <= params.to_date)
        
        query = Notification.find(*conditions)
        
        return await query.sort(-Notification.created_at).skip(params.skip).limit(params.limit).to_list()
    
    @staticmethod
    async def get_statistics(user_id: str) -> NotificationStats:
        """Get notification statistics for a user."""
        notifications = await Notification.find(
            Notification.user_id == PydanticObjectId(user_id),
            Notification.is_deleted == False
        ).to_list()
        
        total = len(notifications)
        unread = sum(1 for n in notifications if not n.read)
        read = total - unread
        
        # Count by type
        by_type: dict[str, int] = {}
        for notification in notifications:
            by_type[notification.type] = by_type.get(notification.type, 0) + 1
        
        # Count by priority
        by_priority: dict[str, int] = {}
        for notification in notifications:
            by_priority[notification.priority] = by_priority.get(notification.priority, 0) + 1
        
        return NotificationStats(
            total=total,
            unread=unread,
            read=read,
            by_type=by_type,
            by_priority=by_priority
        )
    
    @staticmethod
    async def get_by_task_id(task_id: str) -> list[Notification]:
        """Get all notifications for a specific task."""
        return await Notification.find(
            Notification.task_id == PydanticObjectId(task_id),
            Notification.is_deleted == False
        ).to_list()
    
    @staticmethod
    async def create_task_assigned_notification(
        user_id: str,
        task_id: str,
        task_title: str,
        assigned_by: str
    ) -> Notification:
        """Create notification when task is assigned.
        
        Implements: In-App Notification - Task Assignment
        When task is assigned, create in-app notification.
        """
        notification_data = NotificationCreate(
            user_id=user_id,
            type="task_assigned",
            task_id=task_id,
            title="New Task Assigned",
            message=f"You have been assigned to task: {task_title}",
            priority="normal",
            action_url=f"/tasks/{task_id}"
        )
        return await NotificationService.create(notification_data)
    
    @staticmethod
    async def create_task_completed_notification(
        user_id: str,
        task_id: str,
        task_title: str,
        completed_by: str
    ) -> Notification:
        """Create notification when task is completed."""
        notification_data = NotificationCreate(
            user_id=user_id,
            type="task_completed",
            task_id=task_id,
            title="Task Completed",
            message=f"Task '{task_title}' has been completed by {completed_by}",
            priority="normal",
            action_url=f"/tasks/{task_id}"
        )
        return await NotificationService.create(notification_data)
    
    @staticmethod
    async def create_task_due_notification(
        user_id: str,
        task_id: str,
        task_title: str,
        due_date: datetime
    ) -> Notification:
        """Create notification for task due date reminder."""
        notification_data = NotificationCreate(
            user_id=user_id,
            type="task_due",
            task_id=task_id,
            title="Task Due Soon",
            message=f"Task '{task_title}' is due on {due_date.strftime('%Y-%m-%d %H:%M')}",
            priority="high",
            action_url=f"/tasks/{task_id}"
        )
        return await NotificationService.create(notification_data)
    
    @staticmethod
    async def create_status_changed_notification(
        user_id: str,
        task_id: str,
        task_title: str,
        old_status: str,
        new_status: str
    ) -> Notification:
        """Create notification when task status changes."""
        notification_data = NotificationCreate(
            user_id=user_id,
            type="status_changed",
            task_id=task_id,
            title="Task Status Updated",
            message=f"Task '{task_title}' status changed from {old_status} to {new_status}",
            priority="normal",
            action_url=f"/tasks/{task_id}"
        )
        return await NotificationService.create(notification_data)
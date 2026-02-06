from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


class NotificationCreate(BaseModel):
    """Schema for creating a new notification."""
    
    user_id: str = Field(..., description="User ID who receives the notification")
    type: str = Field(..., description="Notification type")
    task_id: Optional[str] = Field(None, description="Related task ID if applicable")
    title: str = Field(..., min_length=1, max_length=200, description="Notification title")
    message: str = Field(..., min_length=1, max_length=1000, description="Notification message")
    icon: Optional[str] = Field(None, description="Icon identifier")
    priority: str = Field(default="normal", description="Notification priority")
    action_url: Optional[str] = Field(None, description="Action URL")
    
    @field_validator('type')
    @classmethod
    def validate_type(cls, v: str) -> str:
        allowed_types = ['task_assigned', 'task_completed', 'task_due', 'status_changed', 'system', 'reminder']
        if v not in allowed_types:
            raise ValueError(f"Type must be one of: {', '.join(allowed_types)}")
        return v
    
    @field_validator('priority')
    @classmethod
    def validate_priority(cls, v: str) -> str:
        allowed_priorities = ['low', 'normal', 'high', 'urgent']
        if v not in allowed_priorities:
            raise ValueError(f"Priority must be one of: {', '.join(allowed_priorities)}")
        return v


class NotificationUpdate(BaseModel):
    """Schema for updating a notification."""
    
    read: Optional[bool] = Field(None, description="Mark as read/unread")
    is_deleted: Optional[bool] = Field(None, description="Soft delete flag")


class BulkNotificationUpdate(BaseModel):
    """Schema for bulk updating notifications."""
    
    notification_ids: list[str] = Field(..., min_length=1, description="List of notification IDs to update")
    read: Optional[bool] = Field(None, description="Mark as read/unread")
    is_deleted: Optional[bool] = Field(None, description="Soft delete flag")


class NotificationResponse(BaseModel):
    """Schema for notification response."""
    
    id: str = Field(alias="_id", description="Notification ID")
    user_id: str = Field(..., description="User ID")
    type: str = Field(..., description="Notification type")
    task_id: Optional[str] = Field(None, description="Related task ID")
    title: str = Field(..., description="Notification title")
    message: str = Field(..., description="Notification message")
    read: bool = Field(..., description="Read status")
    read_at: Optional[datetime] = Field(None, description="Read timestamp")
    is_deleted: bool = Field(..., description="Deleted status")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Update timestamp")
    icon: Optional[str] = Field(None, description="Icon identifier")
    priority: str = Field(..., description="Priority level")
    action_url: Optional[str] = Field(None, description="Action URL")
    
    class Config:
        populate_by_name = True
        json_schema_extra = {
            "example": {
                "_id": "507f1f77bcf86cd799439011",
                "user_id": "507f1f77bcf86cd799439012",
                "type": "task_assigned",
                "task_id": "507f1f77bcf86cd799439013",
                "title": "New Task Assigned",
                "message": "You have been assigned to task: Complete project documentation",
                "read": False,
                "read_at": None,
                "is_deleted": False,
                "created_at": "2024-01-15T10:30:00Z",
                "updated_at": "2024-01-15T10:30:00Z",
                "icon": "task",
                "priority": "normal",
                "action_url": "/tasks/507f1f77bcf86cd799439013"
            }
        }


class NotificationStats(BaseModel):
    """Schema for notification statistics."""
    
    total: int = Field(..., description="Total notifications")
    unread: int = Field(..., description="Unread notifications count")
    read: int = Field(..., description="Read notifications count")
    by_type: dict[str, int] = Field(default_factory=dict, description="Count by notification type")
    by_priority: dict[str, int] = Field(default_factory=dict, description="Count by priority")


class NotificationSearchParams(BaseModel):
    """Schema for notification search parameters."""
    
    query: Optional[str] = Field(None, description="Search query for title, message, or task details")
    type: Optional[str] = Field(None, description="Filter by notification type")
    read: Optional[bool] = Field(None, description="Filter by read status")
    priority: Optional[str] = Field(None, description="Filter by priority")
    from_date: Optional[datetime] = Field(None, description="Filter from date")
    to_date: Optional[datetime] = Field(None, description="Filter to date")
    skip: int = Field(default=0, ge=0, description="Number of records to skip")
    limit: int = Field(default=20, ge=1, le=100, description="Number of records to return")
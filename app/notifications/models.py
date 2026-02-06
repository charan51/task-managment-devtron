from beanie import Document, PydanticObjectId
from pydantic import Field
from datetime import datetime
from typing import Optional


class Notification(Document):
    """Notification model for in-app and email notifications."""
    
    user_id: PydanticObjectId = Field(..., description="User who receives the notification")
    type: str = Field(..., description="Notification type (task_assigned, task_completed, task_due, status_changed)")
    task_id: Optional[PydanticObjectId] = Field(None, description="Related task ID if applicable")
    title: str = Field(..., description="Notification title")
    message: str = Field(..., description="Notification message content")
    read: bool = Field(default=False, description="Whether notification has been read")
    read_at: Optional[datetime] = Field(None, description="Timestamp when notification was marked as read")
    is_deleted: bool = Field(default=False, description="Soft delete flag")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")
    
    # Metadata for notification display
    icon: Optional[str] = Field(None, description="Icon identifier for UI display")
    priority: str = Field(default="normal", description="Notification priority (low, normal, high, urgent)")
    action_url: Optional[str] = Field(None, description="URL to navigate when notification is clicked")
    
    class Settings:
        name = "notifications"
        indexes = [
            "user_id",
            "type",
            "task_id",
            "read",
            "is_deleted",
            "created_at",
            [("user_id", 1), ("read", 1), ("is_deleted", 1)],  # Compound index for efficient queries
            [("user_id", 1), ("created_at", -1)],  # For chronological listing
        ]

    class Config:
        json_schema_extra = {
            "example": {
                "user_id": "507f1f77bcf86cd799439011",
                "type": "task_assigned",
                "task_id": "507f1f77bcf86cd799439012",
                "title": "New Task Assigned",
                "message": "You have been assigned to task: Complete project documentation",
                "read": False,
                "icon": "task",
                "priority": "normal",
                "action_url": "/tasks/507f1f77bcf86cd799439012"
            }
        }
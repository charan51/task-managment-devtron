from beanie import Document, PydanticObjectId
from pydantic import Field
from datetime import datetime
from typing import Optional


class Task(Document):
    """Task model for task management."""
    
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    status: str = Field(..., pattern="^(todo|in_progress|completed|cancelled)$")
    priority: str = Field(..., pattern="^(low|medium|high|urgent)$")
    due_date: Optional[datetime] = None
    created_by: PydanticObjectId
    assigned_to: Optional[PydanticObjectId] = None
    completed_at: Optional[datetime] = None
    version: int = Field(default=1)  # For optimistic locking
    locked_by: Optional[PydanticObjectId] = None  # For concurrent edit prevention
    locked_at: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "tasks"
        indexes = [
            "status",
            "priority",
            "assigned_to",
            "created_by",
            "due_date",
            [("status", 1), ("priority", -1)],  # Compound index for filtering
        ]


class TaskHistory(Document):
    """Task history model for tracking all changes to tasks."""
    
    task_id: PydanticObjectId
    changed_by: PydanticObjectId
    change_type: str = Field(..., pattern="^(created|updated|assigned|completed|status_changed|priority_changed|deleted)$")
    field_name: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    description: Optional[str] = None  # Human-readable description of change
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "task_history"
        indexes = [
            "task_id",
            "changed_by",
            [("task_id", 1), ("created_at", -1)],  # For efficient history queries
        ]
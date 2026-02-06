from pydantic import BaseModel, Field, field_validator
from datetime import datetime
from typing import Optional


class TaskCreate(BaseModel):
    """Schema for creating a new task."""
    
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, description="Task description")
    status: str = Field(default="todo", pattern="^(todo|in_progress|completed|cancelled)$")
    priority: str = Field(..., pattern="^(low|medium|high|urgent)$", description="Task priority")
    due_date: Optional[datetime] = Field(None, description="Task due date")
    assigned_to: Optional[str] = Field(None, description="User ID to assign task to")
    
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v):
        if v and v < datetime.utcnow():
            raise ValueError('Due date cannot be in the past')
        return v


class TaskUpdate(BaseModel):
    """Schema for updating an existing task."""
    
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = None
    status: Optional[str] = Field(None, pattern="^(todo|in_progress|completed|cancelled)$")
    priority: Optional[str] = Field(None, pattern="^(low|medium|high|urgent)$")
    due_date: Optional[datetime] = None
    assigned_to: Optional[str] = None
    version: int = Field(..., description="Current version for optimistic locking")
    
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v):
        if v and v < datetime.utcnow():
            raise ValueError('Due date cannot be in the past')
        return v


class TaskAssign(BaseModel):
    """Schema for assigning a task to a user."""
    
    assigned_to: str = Field(..., description="User ID to assign task to")
    version: int = Field(..., description="Current version for optimistic locking")


class TaskComplete(BaseModel):
    """Schema for completing a task."""
    
    version: int = Field(..., description="Current version for optimistic locking")


class TaskResponse(BaseModel):
    """Schema for task response."""
    
    id: str = Field(alias="_id")
    title: str
    description: Optional[str] = None
    status: str
    priority: str
    due_date: Optional[datetime] = None
    created_by: str
    assigned_to: Optional[str] = None
    completed_at: Optional[datetime] = None
    version: int
    locked_by: Optional[str] = None
    locked_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    
    # Computed fields for UI
    is_overdue: bool = False
    priority_color: str = ""
    status_label: str = ""
    
    class Config:
        populate_by_name = True


class TaskHistoryResponse(BaseModel):
    """Schema for task history response."""
    
    id: str = Field(alias="_id")
    task_id: str
    changed_by: str
    change_type: str
    field_name: Optional[str] = None
    old_value: Optional[str] = None
    new_value: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime
    
    # Computed field for relative time
    relative_time: str = ""
    
    class Config:
        populate_by_name = True


class TaskFilterParams(BaseModel):
    """Schema for task filtering parameters."""
    
    status: Optional[list[str]] = Field(None, description="Filter by status (multiple)")
    priority: Optional[list[str]] = Field(None, description="Filter by priority (multiple)")
    assigned_to: Optional[str] = Field(None, description="Filter by assignee")
    created_by: Optional[str] = Field(None, description="Filter by creator")
    search: Optional[str] = Field(None, description="Search in title and description")
    due_date_from: Optional[datetime] = Field(None, description="Filter tasks due after this date")
    due_date_to: Optional[datetime] = Field(None, description="Filter tasks due before this date")
    is_overdue: Optional[bool] = Field(None, description="Filter overdue tasks")
    skip: int = Field(default=0, ge=0)
    limit: int = Field(default=100, ge=1, le=1000)


class TaskStats(BaseModel):
    """Schema for task statistics."""
    
    total: int
    by_status: dict[str, int]
    by_priority: dict[str, int]
    overdue: int
    completed_today: int
    assigned_to_me: int
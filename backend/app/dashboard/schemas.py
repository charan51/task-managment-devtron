"""Dashboard schemas.

This module defines Pydantic schemas for dashboard API requests and responses.
"""

from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import Optional, List, Dict, Any


class TaskSummary(BaseModel):
    """Summary of a task for dashboard display."""
    id: str = Field(alias="_id")
    title: str
    description: Optional[str] = None
    status: str
    priority: str
    due_date: Optional[datetime] = None
    assigned_to: Optional[str] = None
    assigned_to_name: Optional[str] = None
    created_by: str
    created_by_name: Optional[str] = None
    completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime
    is_overdue: bool = False
    
    model_config = ConfigDict(populate_by_name=True)


class DashboardStatsResponse(BaseModel):
    """Dashboard statistics response."""
    total_tasks: int = 0
    pending_tasks: int = 0
    in_progress_tasks: int = 0
    completed_tasks: int = 0
    overdue_tasks: int = 0
    high_priority_tasks: int = 0
    tasks_due_today: int = 0
    tasks_due_this_week: int = 0
    completion_rate: float = 0.0
    average_completion_time: float = 0.0
    tasks: List[TaskSummary] = Field(default_factory=list)
    last_calculated: datetime
    
    model_config = ConfigDict(populate_by_name=True)


class ActivityItem(BaseModel):
    """Activity feed item."""
    id: str = Field(alias="_id")
    activity_type: str
    task_id: Optional[str] = None
    task_title: Optional[str] = None
    actor_id: str
    actor_name: str
    description: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime
    
    model_config = ConfigDict(populate_by_name=True)


class RecentActivityResponse(BaseModel):
    """Recent activity feed response."""
    activities: List[ActivityItem]
    total: int
    has_more: bool = False
    
    model_config = ConfigDict(populate_by_name=True)


class AdminDashboardResponse(BaseModel):
    """Admin dashboard metrics response."""
    total_users: int = 0
    active_users: int = 0
    total_tasks: int = 0
    completed_tasks: int = 0
    pending_tasks: int = 0
    overdue_tasks: int = 0
    active_sessions: int = 0
    system_health_status: str = "healthy"
    average_task_completion_time: float = 0.0
    user_growth_rate: float = 0.0
    task_completion_rate: float = 0.0
    users_by_role: Dict[str, int] = Field(default_factory=dict)
    tasks_by_status: Dict[str, int] = Field(default_factory=dict)
    tasks_by_priority: Dict[str, int] = Field(default_factory=dict)
    last_calculated: datetime
    recent_users: List[Dict[str, Any]] = Field(default_factory=list)
    recent_tasks: List[TaskSummary] = Field(default_factory=list)
    
    model_config = ConfigDict(populate_by_name=True)


class DashboardFilterParams(BaseModel):
    """Filter parameters for dashboard queries."""
    status: Optional[str] = None
    priority: Optional[str] = None
    include_completed: bool = True
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    
    model_config = ConfigDict(populate_by_name=True)


class ActivityFilterParams(BaseModel):
    """Filter parameters for activity feed."""
    activity_type: Optional[str] = None
    task_id: Optional[str] = None
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    limit: int = Field(default=50, ge=1, le=200)
    skip: int = Field(default=0, ge=0)
    
    model_config = ConfigDict(populate_by_name=True)
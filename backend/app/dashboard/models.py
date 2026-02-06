"""Dashboard models.

This module defines the data models for dashboard entities.
Note: Dashboard primarily aggregates data from Task and User models,
so no new document models are needed here.
"""

from beanie import Document, PydanticObjectId
from pydantic import Field
from datetime import datetime
from typing import Optional

# Import related models for type hints and aggregation
from app.taskmanagement.models import Task
from app.usermanagement.models import User


class DashboardStats(Document):
    """Dashboard statistics cache model.
    
    This model caches computed dashboard statistics to improve performance.
    Statistics are refreshed periodically or on-demand.
    """
    user_id: PydanticObjectId
    total_tasks: int = 0
    pending_tasks: int = 0
    in_progress_tasks: int = 0
    completed_tasks: int = 0
    overdue_tasks: int = 0
    high_priority_tasks: int = 0
    tasks_due_today: int = 0
    tasks_due_this_week: int = 0
    completion_rate: float = 0.0
    average_completion_time: float = 0.0  # in hours
    last_calculated: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "dashboard_stats"
        indexes = [
            "user_id",
            "last_calculated"
        ]


class ActivityFeedItem(Document):
    """Activity feed item model.
    
    Stores recent activities for quick retrieval in dashboard.
    """
    user_id: PydanticObjectId
    activity_type: str  # task_created, task_assigned, task_completed, task_updated, status_changed
    task_id: Optional[PydanticObjectId] = None
    task_title: Optional[str] = None
    actor_id: PydanticObjectId  # User who performed the action
    actor_name: str
    description: str
    metadata: dict = Field(default_factory=dict)  # Additional context
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "activity_feed"
        indexes = [
            "user_id",
            "timestamp",
            "activity_type",
            "task_id"
        ]


class AdminDashboardMetrics(Document):
    """Admin dashboard metrics cache.
    
    Stores system-wide metrics for admin dashboard.
    """
    total_users: int = 0
    active_users: int = 0  # Users active in last 30 days
    total_tasks: int = 0
    completed_tasks: int = 0
    pending_tasks: int = 0
    overdue_tasks: int = 0
    active_sessions: int = 0
    system_health_status: str = "healthy"  # healthy, degraded, critical
    average_task_completion_time: float = 0.0  # in hours
    user_growth_rate: float = 0.0  # percentage
    task_completion_rate: float = 0.0  # percentage
    users_by_role: dict = Field(default_factory=dict)
    tasks_by_status: dict = Field(default_factory=dict)
    tasks_by_priority: dict = Field(default_factory=dict)
    last_calculated: datetime = Field(default_factory=datetime.utcnow)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "admin_dashboard_metrics"
        indexes = [
            "last_calculated"
        ]
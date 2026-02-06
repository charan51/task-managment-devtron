"""Dashboard router.

This module defines FastAPI routes for dashboard operations.
"""

from fastapi import APIRouter, HTTPException, Depends, Query, status
from typing import Optional
from datetime import datetime

from app.dashboard.service import DashboardService
from app.dashboard.schemas import (
    DashboardStatsResponse,
    RecentActivityResponse,
    AdminDashboardResponse,
    DashboardFilterParams,
    ActivityFilterParams
)
from app.core.security import get_current_user
from app.usermanagement.models import User

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])
admin_router = APIRouter(prefix="/api/admin/dashboard", tags=["Admin Dashboard"])


@router.get("/stats", response_model=DashboardStatsResponse)
async def get_dashboard_stats(
    status: Optional[str] = Query(None, description="Filter by task status"),
    priority: Optional[str] = Query(None, description="Filter by task priority"),
    include_completed: bool = Query(True, description="Include completed tasks"),
    date_from: Optional[datetime] = Query(None, description="Filter tasks from date"),
    date_to: Optional[datetime] = Query(None, description="Filter tasks to date"),
    force_refresh: bool = Query(False, description="Force refresh of cached stats"),
    current_user: User = Depends(get_current_user)
):
    """Get dashboard statistics for the current user.
    
    Returns:
    - Total tasks count
    - Tasks by status (pending, in_progress, completed)
    - Overdue tasks count
    - High priority tasks count
    - Tasks due today and this week
    - Completion rate and average completion time
    - List of user's tasks with key information
    
    Implements:
    - Dashboard - Task Overview: Display all tasks assigned to user
    - Display user's tasks on dashboard with key information
    - Show empty state message if user has no tasks
    """
    try:
        filters = DashboardFilterParams(
            status=status,
            priority=priority,
            include_completed=include_completed,
            date_from=date_from,
            date_to=date_to
        )
        
        stats = await DashboardService.get_user_dashboard_stats(
            user_id=str(current_user.id),
            filters=filters,
            force_refresh=force_refresh
        )
        
        return stats
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get dashboard stats: {str(e)}"
        )


@router.get("/recent-activity", response_model=RecentActivityResponse)
async def get_recent_activity(
    activity_type: Optional[str] = Query(None, description="Filter by activity type"),
    task_id: Optional[str] = Query(None, description="Filter by task ID"),
    date_from: Optional[datetime] = Query(None, description="Filter activities from date"),
    date_to: Optional[datetime] = Query(None, description="Filter activities to date"),
    limit: int = Query(50, ge=1, le=200, description="Number of activities to return"),
    skip: int = Query(0, ge=0, description="Number of activities to skip"),
    current_user: User = Depends(get_current_user)
):
    """Get recent activity feed for the current user.
    
    Returns paginated list of recent activities including:
    - Task creation, assignment, completion
    - Status changes
    - Priority updates
    - Comments and updates
    
    Implements:
    - Dashboard - Recent Activity Feed: Display activity feed with all recent activities
    """
    try:
        filters = ActivityFilterParams(
            activity_type=activity_type,
            task_id=task_id,
            date_from=date_from,
            date_to=date_to,
            limit=limit,
            skip=skip
        )
        
        activity = await DashboardService.get_recent_activity(
            user_id=str(current_user.id),
            filters=filters
        )
        
        return activity
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get recent activity: {str(e)}"
        )


@router.post("/invalidate-cache", status_code=status.HTTP_204_NO_CONTENT)
async def invalidate_dashboard_cache(
    current_user: User = Depends(get_current_user)
):
    """Invalidate cached dashboard statistics for the current user.
    
    Forces a refresh of dashboard data on next request.
    Useful after bulk operations or when data seems stale.
    """
    try:
        await DashboardService.invalidate_user_cache(str(current_user.id))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to invalidate cache: {str(e)}"
        )


@admin_router.get("", response_model=AdminDashboardResponse)
async def get_admin_dashboard(
    current_user: User = Depends(get_current_user)
):
    """Get admin dashboard with system-wide metrics.
    
    Requires admin role.
    
    Returns:
    - Total users and active users count
    - Total tasks and completion statistics
    - Active sessions count
    - System health status
    - User growth rate
    - Task completion rate
    - Breakdown by role, status, and priority
    - Recent users and tasks
    
    Implements:
    - Admin Dashboard: Display admin-specific metrics including total users,
      active sessions, and system health status
    """
    # Verify admin role
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    try:
        metrics = await DashboardService.get_admin_dashboard()
        return metrics
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get admin dashboard: {str(e)}"
        )


@admin_router.post("/invalidate-cache", status_code=status.HTTP_204_NO_CONTENT)
async def invalidate_admin_cache(
    current_user: User = Depends(get_current_user)
):
    """Invalidate cached admin dashboard metrics.
    
    Requires admin role.
    Forces a refresh of admin dashboard data on next request.
    """
    # Verify admin role
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required"
        )
    
    try:
        await DashboardService.invalidate_admin_cache()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to invalidate cache: {str(e)}"
        )


# Export both routers
__all__ = ["router", "admin_router"]
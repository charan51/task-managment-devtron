"""Dashboard service.

This module implements business logic for dashboard operations including
statistics calculation, activity feed management, and admin metrics.
"""

from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any
from beanie import PydanticObjectId
from beanie.operators import In, And, Or

from app.dashboard.models import (
    DashboardStats,
    ActivityFeedItem,
    AdminDashboardMetrics
)
from app.dashboard.schemas import (
    DashboardStatsResponse,
    TaskSummary,
    ActivityItem,
    RecentActivityResponse,
    AdminDashboardResponse,
    DashboardFilterParams,
    ActivityFilterParams
)

# Import related models and services
from app.taskmanagement.models import Task, TaskHistory
from app.taskmanagement.service import TaskService, TaskHistoryService
from app.usermanagement.models import User
from app.usermanagement.service import UserService
from app.notifications.models import Notification
from app.notifications.service import NotificationService
from app.auditlog.models import AuditLog
from app.auditlog.service import AuditLogService


class DashboardService:
    """Service for dashboard operations."""
    
    @staticmethod
    async def get_user_dashboard_stats(
        user_id: str,
        filters: Optional[DashboardFilterParams] = None,
        force_refresh: bool = False
    ) -> DashboardStatsResponse:
        """Get dashboard statistics for a user.
        
        Implements:
        - Dashboard - Task Overview: Display all tasks assigned to user
        - Display user's tasks on dashboard: Query tasks where assigned_to = current_user OR created_by = current_user
        - Display task cards with key information (title, assignee, status, priority)
        - Show empty state message if user has no tasks
        
        Args:
            user_id: User ID
            filters: Optional filter parameters
            force_refresh: Force recalculation of stats
            
        Returns:
            DashboardStatsResponse with statistics and task list
        """
        user_obj_id = PydanticObjectId(user_id)
        
        # Check if we have cached stats and they're recent (< 5 minutes old)
        if not force_refresh:
            cached_stats = await DashboardStats.find_one(
                DashboardStats.user_id == user_obj_id,
                DashboardStats.last_calculated > datetime.utcnow() - timedelta(minutes=5)
            )
            if cached_stats:
                # Get tasks for display
                tasks = await DashboardService._get_user_tasks(user_id, filters)
                return DashboardStatsResponse(
                    total_tasks=cached_stats.total_tasks,
                    pending_tasks=cached_stats.pending_tasks,
                    in_progress_tasks=cached_stats.in_progress_tasks,
                    completed_tasks=cached_stats.completed_tasks,
                    overdue_tasks=cached_stats.overdue_tasks,
                    high_priority_tasks=cached_stats.high_priority_tasks,
                    tasks_due_today=cached_stats.tasks_due_today,
                    tasks_due_this_week=cached_stats.tasks_due_this_week,
                    completion_rate=cached_stats.completion_rate,
                    average_completion_time=cached_stats.average_completion_time,
                    tasks=tasks,
                    last_calculated=cached_stats.last_calculated
                )
        
        # Calculate fresh statistics
        stats = await DashboardService._calculate_user_stats(user_id, filters)
        
        # Cache the statistics
        cached = await DashboardStats.find_one(DashboardStats.user_id == user_obj_id)
        if cached:
            cached.total_tasks = stats["total_tasks"]
            cached.pending_tasks = stats["pending_tasks"]
            cached.in_progress_tasks = stats["in_progress_tasks"]
            cached.completed_tasks = stats["completed_tasks"]
            cached.overdue_tasks = stats["overdue_tasks"]
            cached.high_priority_tasks = stats["high_priority_tasks"]
            cached.tasks_due_today = stats["tasks_due_today"]
            cached.tasks_due_this_week = stats["tasks_due_this_week"]
            cached.completion_rate = stats["completion_rate"]
            cached.average_completion_time = stats["average_completion_time"]
            cached.last_calculated = datetime.utcnow()
            cached.updated_at = datetime.utcnow()
            await cached.save()
        else:
            cached = DashboardStats(
                user_id=user_obj_id,
                **stats,
                last_calculated=datetime.utcnow()
            )
            await cached.insert()
        
        # Get tasks for display
        tasks = await DashboardService._get_user_tasks(user_id, filters)
        
        return DashboardStatsResponse(
            **stats,
            tasks=tasks,
            last_calculated=cached.last_calculated
        )
    
    @staticmethod
    async def _calculate_user_stats(
        user_id: str,
        filters: Optional[DashboardFilterParams] = None
    ) -> Dict[str, Any]:
        """Calculate statistics for a user's tasks."""
        user_obj_id = PydanticObjectId(user_id)
        now = datetime.utcnow()
        today_start = datetime(now.year, now.month, now.day)
        today_end = today_start + timedelta(days=1)
        week_end = today_start + timedelta(days=7)
        
        # Build base query: tasks assigned to or created by user
        base_conditions = [
            Or(
                Task.assigned_to == user_obj_id,
                Task.created_by == user_obj_id
            )
        ]
        
        # Apply filters if provided
        if filters:
            if filters.status:
                base_conditions.append(Task.status == filters.status)
            if filters.priority:
                base_conditions.append(Task.priority == filters.priority)
            if filters.date_from:
                base_conditions.append(Task.created_at >= filters.date_from)
            if filters.date_to:
                base_conditions.append(Task.created_at <= filters.date_to)
        
        # Get all relevant tasks
        all_tasks = await Task.find(*base_conditions).to_list()
        
        # Calculate statistics
        total_tasks = len(all_tasks)
        pending_tasks = len([t for t in all_tasks if t.status == "pending"])
        in_progress_tasks = len([t for t in all_tasks if t.status == "in_progress"])
        completed_tasks = len([t for t in all_tasks if t.status == "completed"])
        
        # Overdue tasks: not completed and due_date < now
        overdue_tasks = len([
            t for t in all_tasks
            if t.status != "completed" and t.due_date and t.due_date < now
        ])
        
        # High priority tasks
        high_priority_tasks = len([t for t in all_tasks if t.priority == "high"])
        
        # Tasks due today
        tasks_due_today = len([
            t for t in all_tasks
            if t.due_date and today_start <= t.due_date < today_end
        ])
        
        # Tasks due this week
        tasks_due_this_week = len([
            t for t in all_tasks
            if t.due_date and today_start <= t.due_date < week_end
        ])
        
        # Completion rate
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0.0
        
        # Average completion time (in hours)
        completed_with_time = [
            t for t in all_tasks
            if t.status == "completed" and t.completed_at
        ]
        if completed_with_time:
            total_time = sum([
                (t.completed_at - t.created_at).total_seconds() / 3600
                for t in completed_with_time
            ])
            average_completion_time = total_time / len(completed_with_time)
        else:
            average_completion_time = 0.0
        
        return {
            "total_tasks": total_tasks,
            "pending_tasks": pending_tasks,
            "in_progress_tasks": in_progress_tasks,
            "completed_tasks": completed_tasks,
            "overdue_tasks": overdue_tasks,
            "high_priority_tasks": high_priority_tasks,
            "tasks_due_today": tasks_due_today,
            "tasks_due_this_week": tasks_due_this_week,
            "completion_rate": round(completion_rate, 2),
            "average_completion_time": round(average_completion_time, 2)
        }
    
    @staticmethod
    async def _get_user_tasks(
        user_id: str,
        filters: Optional[DashboardFilterParams] = None
    ) -> List[TaskSummary]:
        """Get tasks for dashboard display with key information."""
        user_obj_id = PydanticObjectId(user_id)
        now = datetime.utcnow()
        
        # Build query
        conditions = [
            Or(
                Task.assigned_to == user_obj_id,
                Task.created_by == user_obj_id
            )
        ]
        
        # Apply filters
        if filters:
            if filters.status:
                conditions.append(Task.status == filters.status)
            if filters.priority:
                conditions.append(Task.priority == filters.priority)
            if not filters.include_completed:
                conditions.append(Task.status != "completed")
            if filters.date_from:
                conditions.append(Task.created_at >= filters.date_from)
            if filters.date_to:
                conditions.append(Task.created_at <= filters.date_to)
        
        # Get tasks sorted by priority and due date
        tasks = await Task.find(*conditions).sort(
            [("priority", -1), ("due_date", 1)]
        ).to_list()
        
        # Get user information for assignees and creators
        user_ids = set()
        for task in tasks:
            user_ids.add(str(task.created_by))
            if task.assigned_to:
                user_ids.add(str(task.assigned_to))
        
        users = await User.find(In(User.id, [PydanticObjectId(uid) for uid in user_ids])).to_list()
        user_map = {str(u.id): u.name for u in users}
        
        # Convert to TaskSummary
        task_summaries = []
        for task in tasks:
            is_overdue = (
                task.status != "completed" and
                task.due_date is not None and
                task.due_date < now
            )
            
            task_summaries.append(TaskSummary(
                _id=str(task.id),
                title=task.title,
                description=task.description,
                status=task.status,
                priority=task.priority,
                due_date=task.due_date,
                assigned_to=str(task.assigned_to) if task.assigned_to else None,
                assigned_to_name=user_map.get(str(task.assigned_to)) if task.assigned_to else None,
                created_by=str(task.created_by),
                created_by_name=user_map.get(str(task.created_by)),
                completed_at=task.completed_at,
                created_at=task.created_at,
                updated_at=task.updated_at,
                is_overdue=is_overdue
            ))
        
        return task_summaries
    
    @staticmethod
    async def get_recent_activity(
        user_id: str,
        filters: Optional[ActivityFilterParams] = None
    ) -> RecentActivityResponse:
        """Get recent activity feed for a user.
        
        Implements:
        - Dashboard - Recent Activity Feed: Display activity feed with all recent activities
        
        Args:
            user_id: User ID
            filters: Optional filter parameters
            
        Returns:
            RecentActivityResponse with activity items
        """
        user_obj_id = PydanticObjectId(user_id)
        
        # Build query conditions
        conditions = [ActivityFeedItem.user_id == user_obj_id]
        
        if filters:
            if filters.activity_type:
                conditions.append(ActivityFeedItem.activity_type == filters.activity_type)
            if filters.task_id:
                conditions.append(ActivityFeedItem.task_id == PydanticObjectId(filters.task_id))
            if filters.date_from:
                conditions.append(ActivityFeedItem.timestamp >= filters.date_from)
            if filters.date_to:
                conditions.append(ActivityFeedItem.timestamp <= filters.date_to)
        
        # Get total count
        total = await ActivityFeedItem.find(*conditions).count()
        
        # Get paginated activities
        skip = filters.skip if filters else 0
        limit = filters.limit if filters else 50
        
        activities = await ActivityFeedItem.find(*conditions).sort(
            [("timestamp", -1)]
        ).skip(skip).limit(limit).to_list()
        
        # Convert to response format
        activity_items = [
            ActivityItem(
                _id=str(a.id),
                activity_type=a.activity_type,
                task_id=str(a.task_id) if a.task_id else None,
                task_title=a.task_title,
                actor_id=str(a.actor_id),
                actor_name=a.actor_name,
                description=a.description,
                metadata=a.metadata,
                timestamp=a.timestamp
            )
            for a in activities
        ]
        
        has_more = (skip + limit) < total
        
        return RecentActivityResponse(
            activities=activity_items,
            total=total,
            has_more=has_more
        )
    
    @staticmethod
    async def create_activity(
        user_id: str,
        activity_type: str,
        actor_id: str,
        actor_name: str,
        description: str,
        task_id: Optional[str] = None,
        task_title: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> ActivityFeedItem:
        """Create a new activity feed item.
        
        Args:
            user_id: User ID who should see this activity
            activity_type: Type of activity
            actor_id: User who performed the action
            actor_name: Name of actor
            description: Activity description
            task_id: Optional task ID
            task_title: Optional task title
            metadata: Optional additional context
            
        Returns:
            Created ActivityFeedItem
        """
        activity = ActivityFeedItem(
            user_id=PydanticObjectId(user_id),
            activity_type=activity_type,
            task_id=PydanticObjectId(task_id) if task_id else None,
            task_title=task_title,
            actor_id=PydanticObjectId(actor_id),
            actor_name=actor_name,
            description=description,
            metadata=metadata or {},
            timestamp=datetime.utcnow()
        )
        await activity.insert()
        return activity
    
    @staticmethod
    async def get_admin_dashboard() -> AdminDashboardResponse:
        """Get admin dashboard metrics.
        
        Implements:
        - Admin Dashboard: Display admin-specific metrics including total users,
          active sessions, and system health status
        
        Returns:
            AdminDashboardResponse with system-wide metrics
        """
        # Check for cached metrics (< 10 minutes old)
        cached = await AdminDashboardMetrics.find_one(
            AdminDashboardMetrics.last_calculated > datetime.utcnow() - timedelta(minutes=10)
        )
        
        if cached:
            # Get recent users and tasks for display
            recent_users = await DashboardService._get_recent_users()
            recent_tasks = await DashboardService._get_recent_tasks()
            
            return AdminDashboardResponse(
                total_users=cached.total_users,
                active_users=cached.active_users,
                total_tasks=cached.total_tasks,
                completed_tasks=cached.completed_tasks,
                pending_tasks=cached.pending_tasks,
                overdue_tasks=cached.overdue_tasks,
                active_sessions=cached.active_sessions,
                system_health_status=cached.system_health_status,
                average_task_completion_time=cached.average_task_completion_time,
                user_growth_rate=cached.user_growth_rate,
                task_completion_rate=cached.task_completion_rate,
                users_by_role=cached.users_by_role,
                tasks_by_status=cached.tasks_by_status,
                tasks_by_priority=cached.tasks_by_priority,
                last_calculated=cached.last_calculated,
                recent_users=recent_users,
                recent_tasks=recent_tasks
            )
        
        # Calculate fresh metrics
        metrics = await DashboardService._calculate_admin_metrics()
        
        # Cache the metrics
        cached = await AdminDashboardMetrics.find_one()
        if cached:
            for key, value in metrics.items():
                setattr(cached, key, value)
            cached.last_calculated = datetime.utcnow()
            cached.updated_at = datetime.utcnow()
            await cached.save()
        else:
            cached = AdminDashboardMetrics(
                **metrics,
                last_calculated=datetime.utcnow()
            )
            await cached.insert()
        
        # Get recent users and tasks
        recent_users = await DashboardService._get_recent_users()
        recent_tasks = await DashboardService._get_recent_tasks()
        
        return AdminDashboardResponse(
            **metrics,
            last_calculated=cached.last_calculated,
            recent_users=recent_users,
            recent_tasks=recent_tasks
        )
    
    @staticmethod
    async def _calculate_admin_metrics() -> Dict[str, Any]:
        """Calculate system-wide admin metrics."""
        now = datetime.utcnow()
        thirty_days_ago = now - timedelta(days=30)
        
        # User metrics
        all_users = await User.find_all().to_list()
        total_users = len(all_users)
        active_users = len([
            u for u in all_users
            if u.updated_at >= thirty_days_ago
        ])
        
        # Users by role
        users_by_role = {}
        for user in all_users:
            role = user.role
            users_by_role[role] = users_by_role.get(role, 0) + 1
        
        # Task metrics
        all_tasks = await Task.find_all().to_list()
        total_tasks = len(all_tasks)
        completed_tasks = len([t for t in all_tasks if t.status == "completed"])
        pending_tasks = len([t for t in all_tasks if t.status == "pending"])
        overdue_tasks = len([
            t for t in all_tasks
            if t.status != "completed" and t.due_date and t.due_date < now
        ])
        
        # Tasks by status
        tasks_by_status = {}
        for task in all_tasks:
            status = task.status
            tasks_by_status[status] = tasks_by_status.get(status, 0) + 1
        
        # Tasks by priority
        tasks_by_priority = {}
        for task in all_tasks:
            priority = task.priority
            tasks_by_priority[priority] = tasks_by_priority.get(priority, 0) + 1
        
        # Active sessions (count recent audit logs for login)
        recent_logins = await AuditLog.find(
            AuditLog.action == "login",
            AuditLog.timestamp >= thirty_days_ago
        ).to_list()
        active_sessions = len(set([str(log.user_id) for log in recent_logins]))
        
        # System health status
        system_health_status = "healthy"
        if overdue_tasks > total_tasks * 0.3:  # More than 30% overdue
            system_health_status = "degraded"
        if overdue_tasks > total_tasks * 0.5:  # More than 50% overdue
            system_health_status = "critical"
        
        # Average task completion time
        completed_with_time = [
            t for t in all_tasks
            if t.status == "completed" and t.completed_at
        ]
        if completed_with_time:
            total_time = sum([
                (t.completed_at - t.created_at).total_seconds() / 3600
                for t in completed_with_time
            ])
            average_task_completion_time = total_time / len(completed_with_time)
        else:
            average_task_completion_time = 0.0
        
        # User growth rate (last 30 days vs previous 30 days)
        sixty_days_ago = now - timedelta(days=60)
        recent_users = len([u for u in all_users if u.created_at >= thirty_days_ago])
        previous_users = len([
            u for u in all_users
            if sixty_days_ago <= u.created_at < thirty_days_ago
        ])
        if previous_users > 0:
            user_growth_rate = ((recent_users - previous_users) / previous_users) * 100
        else:
            user_growth_rate = 100.0 if recent_users > 0 else 0.0
        
        # Task completion rate
        task_completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0.0
        
        return {
            "total_users": total_users,
            "active_users": active_users,
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "pending_tasks": pending_tasks,
            "overdue_tasks": overdue_tasks,
            "active_sessions": active_sessions,
            "system_health_status": system_health_status,
            "average_task_completion_time": round(average_task_completion_time, 2),
            "user_growth_rate": round(user_growth_rate, 2),
            "task_completion_rate": round(task_completion_rate, 2),
            "users_by_role": users_by_role,
            "tasks_by_status": tasks_by_status,
            "tasks_by_priority": tasks_by_priority
        }
    
    @staticmethod
    async def _get_recent_users(limit: int = 10) -> List[Dict[str, Any]]:
        """Get recently created users."""
        users = await User.find_all().sort([("created_at", -1)]).limit(limit).to_list()
        return [
            {
                "id": str(u.id),
                "name": u.name,
                "email": u.email,
                "role": u.role,
                "status": u.status,
                "created_at": u.created_at
            }
            for u in users
        ]
    
    @staticmethod
    async def _get_recent_tasks(limit: int = 10) -> List[TaskSummary]:
        """Get recently created tasks."""
        tasks = await Task.find_all().sort([("created_at", -1)]).limit(limit).to_list()
        
        # Get user information
        user_ids = set()
        for task in tasks:
            user_ids.add(str(task.created_by))
            if task.assigned_to:
                user_ids.add(str(task.assigned_to))
        
        users = await User.find(In(User.id, [PydanticObjectId(uid) for uid in user_ids])).to_list()
        user_map = {str(u.id): u.name for u in users}
        
        now = datetime.utcnow()
        return [
            TaskSummary(
                _id=str(t.id),
                title=t.title,
                description=t.description,
                status=t.status,
                priority=t.priority,
                due_date=t.due_date,
                assigned_to=str(t.assigned_to) if t.assigned_to else None,
                assigned_to_name=user_map.get(str(t.assigned_to)) if t.assigned_to else None,
                created_by=str(t.created_by),
                created_by_name=user_map.get(str(t.created_by)),
                completed_at=t.completed_at,
                created_at=t.created_at,
                updated_at=t.updated_at,
                is_overdue=(
                    t.status != "completed" and
                    t.due_date is not None and
                    t.due_date < now
                )
            )
            for t in tasks
        ]
    
    @staticmethod
    async def invalidate_user_cache(user_id: str) -> None:
        """Invalidate cached dashboard stats for a user.
        
        Call this when user's tasks change to force refresh.
        """
        user_obj_id = PydanticObjectId(user_id)
        cached = await DashboardStats.find_one(DashboardStats.user_id == user_obj_id)
        if cached:
            await cached.delete()
    
    @staticmethod
    async def invalidate_admin_cache() -> None:
        """Invalidate cached admin dashboard metrics.
        
        Call this when system-wide changes occur.
        """
        cached = await AdminDashboardMetrics.find_one()
        if cached:
            await cached.delete()
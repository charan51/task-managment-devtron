from datetime import datetime, timedelta
from typing import Optional
from beanie import PydanticObjectId
from beanie.operators import In, Or, And, RegEx

from app.taskmanagement.models import Task, TaskHistory
from app.taskmanagement.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskAssign,
    TaskComplete,
    TaskFilterParams,
    TaskResponse,
    TaskHistoryResponse,
    TaskStats,
)

# Cross-module imports for User validation
try:
    from app.auth.models import User
    from app.auth.service import UserService
except ImportError:
    # Fallback if auth module not available
    User = None
    UserService = None

try:
    from app.usermanagement.models import User as UserMgmtUser
    from app.usermanagement.service import UserService as UserMgmtService
except ImportError:
    UserMgmtUser = None
    UserMgmtService = None


class TaskService:
    """Service layer for task management operations."""
    
    @staticmethod
    async def _validate_user_exists(user_id: str) -> bool:
        """Validate that a user exists using available user services."""
        if not user_id:
            return True
        
        # Try auth service first
        if UserService:
            try:
                user = await UserService.get_by_id(user_id)
                if user:
                    return True
            except Exception:
                pass
        
        # Try user management service
        if UserMgmtService:
            try:
                user = await UserMgmtService.get_by_id(user_id)
                if user:
                    return True
            except Exception:
                pass
        
        return False
    
    @staticmethod
    async def _record_history(
        task_id: PydanticObjectId,
        changed_by: PydanticObjectId,
        change_type: str,
        field_name: Optional[str] = None,
        old_value: Optional[str] = None,
        new_value: Optional[str] = None,
        description: Optional[str] = None,
    ) -> TaskHistory:
        """Record a change in task history."""
        history = TaskHistory(
            task_id=task_id,
            changed_by=changed_by,
            change_type=change_type,
            field_name=field_name,
            old_value=old_value,
            new_value=new_value,
            description=description,
        )
        await history.insert()
        return history
    
    @staticmethod
    def _get_priority_color(priority: str) -> str:
        """Get color code for priority."""
        colors = {
            "low": "#4CAF50",
            "medium": "#FF9800",
            "high": "#F44336",
            "urgent": "#9C27B0",
        }
        return colors.get(priority, "#757575")
    
    @staticmethod
    def _get_status_label(status: str) -> str:
        """Get human-readable status label."""
        labels = {
            "todo": "To Do",
            "in_progress": "In Progress",
            "completed": "Completed",
            "cancelled": "Cancelled",
        }
        return labels.get(status, status)
    
    @staticmethod
    def _get_relative_time(dt: datetime) -> str:
        """Format timestamp as relative time (e.g., '2 hours ago')."""
        now = datetime.utcnow()
        diff = now - dt
        
        if diff.days > 365:
            years = diff.days // 365
            return f"{years} year{'s' if years > 1 else ''} ago"
        elif diff.days > 30:
            months = diff.days // 30
            return f"{months} month{'s' if months > 1 else ''} ago"
        elif diff.days > 0:
            return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
        elif diff.seconds > 3600:
            hours = diff.seconds // 3600
            return f"{hours} hour{'s' if hours > 1 else ''} ago"
        elif diff.seconds > 60:
            minutes = diff.seconds // 60
            return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
        else:
            return "just now"
    
    @staticmethod
    def _enrich_task_response(task: Task) -> TaskResponse:
        """Enrich task with computed fields for UI."""
        response = TaskResponse(
            _id=str(task.id),
            title=task.title,
            description=task.description,
            status=task.status,
            priority=task.priority,
            due_date=task.due_date,
            created_by=str(task.created_by),
            assigned_to=str(task.assigned_to) if task.assigned_to else None,
            completed_at=task.completed_at,
            version=task.version,
            locked_by=str(task.locked_by) if task.locked_by else None,
            locked_at=task.locked_at,
            created_at=task.created_at,
            updated_at=task.updated_at,
        )
        
        # Compute is_overdue
        if task.due_date and task.status not in ["completed", "cancelled"]:
            response.is_overdue = task.due_date < datetime.utcnow()
        
        # Add priority color
        response.priority_color = TaskService._get_priority_color(task.priority)
        
        # Add status label
        response.status_label = TaskService._get_status_label(task.status)
        
        return response
    
    @staticmethod
    def _enrich_history_response(history: TaskHistory) -> TaskHistoryResponse:
        """Enrich history with computed fields for UI."""
        response = TaskHistoryResponse(
            _id=str(history.id),
            task_id=str(history.task_id),
            changed_by=str(history.changed_by),
            change_type=history.change_type,
            field_name=history.field_name,
            old_value=history.old_value,
            new_value=history.new_value,
            description=history.description,
            created_at=history.created_at,
        )
        
        # Add relative time
        response.relative_time = TaskService._get_relative_time(history.created_at)
        
        return response
    
    @staticmethod
    async def create(data: TaskCreate, created_by: str) -> TaskResponse:
        """Create a new task with validation and history tracking."""
        # Validate created_by user exists
        if not await TaskService._validate_user_exists(created_by):
            raise ValueError(f"User {created_by} not found")
        
        # Validate assigned_to user exists if provided
        if data.assigned_to:
            if not await TaskService._validate_user_exists(data.assigned_to):
                raise ValueError(f"User {data.assigned_to} not found")
        
        # Create task
        task_data = data.model_dump(exclude_unset=True)
        task_data["created_by"] = PydanticObjectId(created_by)
        if data.assigned_to:
            task_data["assigned_to"] = PydanticObjectId(data.assigned_to)
        
        task = Task(**task_data)
        await task.insert()
        
        # Record creation in history
        await TaskService._record_history(
            task_id=task.id,
            changed_by=PydanticObjectId(created_by),
            change_type="created",
            description=f"Task '{task.title}' created",
        )
        
        # Record assignment if assigned
        if data.assigned_to:
            await TaskService._record_history(
                task_id=task.id,
                changed_by=PydanticObjectId(created_by),
                change_type="assigned",
                field_name="assigned_to",
                new_value=data.assigned_to,
                description=f"Task assigned to user {data.assigned_to}",
            )
        
        return TaskService._enrich_task_response(task)
    
    @staticmethod
    async def get_by_id(task_id: str) -> Optional[TaskResponse]:
        """Get task by ID with enriched response."""
        task = await Task.get(task_id)
        if not task:
            return None
        return TaskService._enrich_task_response(task)
    
    @staticmethod
    async def get_all(
        filters: TaskFilterParams,
        current_user_id: Optional[str] = None,
    ) -> list[TaskResponse]:
        """Get all tasks with filtering, search, and sorting."""
        query_conditions = []
        
        # Filter by status (multiple)
        if filters.status:
            query_conditions.append(In(Task.status, filters.status))
        
        # Filter by priority (multiple) - order by highest priority first
        if filters.priority:
            query_conditions.append(In(Task.priority, filters.priority))
        
        # Filter by assignee
        if filters.assigned_to:
            query_conditions.append(Task.assigned_to == PydanticObjectId(filters.assigned_to))
        
        # Filter by creator
        if filters.created_by:
            query_conditions.append(Task.created_by == PydanticObjectId(filters.created_by))
        
        # Search in title and description
        if filters.search:
            search_pattern = RegEx(filters.search, "i")
            query_conditions.append(
                Or(
                    Task.title == search_pattern,
                    Task.description == search_pattern,
                )
            )
        
        # Filter by due date range
        if filters.due_date_from:
            query_conditions.append(Task.due_date >= filters.due_date_from)
        if filters.due_date_to:
            query_conditions.append(Task.due_date <= filters.due_date_to)
        
        # Filter overdue tasks
        if filters.is_overdue:
            query_conditions.append(Task.due_date < datetime.utcnow())
            query_conditions.append(In(Task.status, ["todo", "in_progress"]))
        
        # Build query
        if query_conditions:
            query = Task.find(And(*query_conditions))
        else:
            query = Task.find_all()
        
        # Sort by priority (urgent > high > medium > low) then by due_date
        priority_order = {"urgent": 0, "high": 1, "medium": 2, "low": 3}
        
        tasks = await query.skip(filters.skip).limit(filters.limit).to_list()
        
        # Sort in Python for complex priority ordering
        if filters.priority:
            tasks.sort(
                key=lambda t: (
                    priority_order.get(t.priority, 999),
                    t.due_date if t.due_date else datetime.max,
                )
            )
        
        return [TaskService._enrich_task_response(task) for task in tasks]
    
    @staticmethod
    async def update(
        task_id: str,
        data: TaskUpdate,
        updated_by: str,
    ) -> TaskResponse:
        """Update task with optimistic locking and history tracking."""
        task = await Task.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Optimistic locking - check version
        if task.version != data.version:
            raise ValueError(
                f"Task has been modified by another user. "
                f"Please refresh and try again. "
                f"(Expected version {data.version}, current version {task.version})"
            )
        
        # Check if task is locked by another user
        if task.locked_by and str(task.locked_by) != updated_by:
            # Check if lock is still valid (5 minutes)
            if task.locked_at and (datetime.utcnow() - task.locked_at) < timedelta(minutes=5):
                raise ValueError(
                    f"Task is currently being edited by another user. "
                    f"Please try again later."
                )
        
        # Validate assigned_to user exists if being updated
        if data.assigned_to is not None:
            if data.assigned_to and not await TaskService._validate_user_exists(data.assigned_to):
                raise ValueError(f"User {data.assigned_to} not found")
        
        # Track changes for history
        update_data = data.model_dump(exclude_unset=True, exclude={"version"})
        changes = []
        
        for field, new_value in update_data.items():
            old_value = getattr(task, field, None)
            if old_value != new_value:
                changes.append({
                    "field_name": field,
                    "old_value": str(old_value) if old_value else None,
                    "new_value": str(new_value) if new_value else None,
                })
        
        # Update task
        update_data["updated_at"] = datetime.utcnow()
        update_data["version"] = task.version + 1
        update_data["locked_by"] = None  # Release lock
        update_data["locked_at"] = None
        
        # Convert assigned_to to ObjectId if present
        if "assigned_to" in update_data and update_data["assigned_to"]:
            update_data["assigned_to"] = PydanticObjectId(update_data["assigned_to"])
        
        await task.update({"$set": update_data})
        
        # Record changes in history
        for change in changes:
            change_type = "updated"
            if change["field_name"] == "status":
                change_type = "status_changed"
            elif change["field_name"] == "priority":
                change_type = "priority_changed"
            elif change["field_name"] == "assigned_to":
                change_type = "assigned"
            
            await TaskService._record_history(
                task_id=task.id,
                changed_by=PydanticObjectId(updated_by),
                change_type=change_type,
                field_name=change["field_name"],
                old_value=change["old_value"],
                new_value=change["new_value"],
                description=f"{change['field_name']} changed from {change['old_value']} to {change['new_value']}",
            )
        
        # Refresh task
        updated_task = await Task.get(task_id)
        return TaskService._enrich_task_response(updated_task)
    
    @staticmethod
    async def assign(
        task_id: str,
        data: TaskAssign,
        assigned_by: str,
    ) -> TaskResponse:
        """Assign task to a user with validation and history tracking."""
        task = await Task.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Optimistic locking
        if task.version != data.version:
            raise ValueError(
                f"Task has been modified by another user. "
                f"Please refresh and try again."
            )
        
        # Validate assigned_to user exists
        if not await TaskService._validate_user_exists(data.assigned_to):
            raise ValueError(f"User {data.assigned_to} not found")
        
        old_assignee = str(task.assigned_to) if task.assigned_to else None
        
        # Update task
        await task.update({
            "$set": {
                "assigned_to": PydanticObjectId(data.assigned_to),
                "updated_at": datetime.utcnow(),
                "version": task.version + 1,
            }
        })
        
        # Record in history
        await TaskService._record_history(
            task_id=task.id,
            changed_by=PydanticObjectId(assigned_by),
            change_type="assigned",
            field_name="assigned_to",
            old_value=old_assignee,
            new_value=data.assigned_to,
            description=f"Task assigned to user {data.assigned_to}",
        )
        
        # Refresh task
        updated_task = await Task.get(task_id)
        return TaskService._enrich_task_response(updated_task)
    
    @staticmethod
    async def complete(
        task_id: str,
        data: TaskComplete,
        completed_by: str,
    ) -> TaskResponse:
        """Mark task as completed with validation and history tracking."""
        task = await Task.get(task_id)
        if not task:
            raise ValueError(f"Task {task_id} not found")
        
        # Optimistic locking
        if task.version != data.version:
            raise ValueError(
                f"Task has been modified by another user. "
                f"Please refresh and try again."
            )
        
        if task.status == "completed":
            raise ValueError("Task is already completed")
        
        old_status = task.status
        
        # Update task
        await task.update({
            "$set": {
                "status": "completed",
                "completed_at": datetime.utcnow(),
                "updated_at": datetime.utcnow(),
                "version": task.version + 1,
            }
        })
        
        # Record in history
        await TaskService._record_history(
            task_id=task.id,
            changed_by=PydanticObjectId(completed_by),
            change_type="completed",
            field_name="status",
            old_value=old_status,
            new_value="completed",
            description="Task marked as completed",
        )
        
        # Refresh task
        updated_task = await Task.get(task_id)
        return TaskService._enrich_task_response(updated_task)
    
    @staticmethod
    async def delete(task_id: str, deleted_by: str) -> bool:
        """Delete task with history tracking."""
        task = await Task.get(task_id)
        if not task:
            return False
        
        # Record deletion in history before deleting
        await TaskService._record_history(
            task_id=task.id,
            changed_by=PydanticObjectId(deleted_by),
            change_type="deleted",
            description=f"Task '{task.title}' deleted",
        )
        
        await task.delete()
        return True
    
    @staticmethod
    async def get_history(
        task_id: str,
        skip: int = 0,
        limit: int = 100,
    ) -> list[TaskHistoryResponse]:
        """Get task history with pagination and relative timestamps."""
        history_items = await TaskHistory.find(
            TaskHistory.task_id == PydanticObjectId(task_id)
        ).sort(-TaskHistory.created_at).skip(skip).limit(limit).to_list()
        
        return [TaskService._enrich_history_response(item) for item in history_items]
    
    @staticmethod
    async def get_by_assignee(assignee_id: str) -> list[TaskResponse]:
        """Get all tasks assigned to a specific user."""
        tasks = await Task.find(
            Task.assigned_to == PydanticObjectId(assignee_id)
        ).to_list()
        return [TaskService._enrich_task_response(task) for task in tasks]
    
    @staticmethod
    async def get_by_creator(creator_id: str) -> list[TaskResponse]:
        """Get all tasks created by a specific user."""
        tasks = await Task.find(
            Task.created_by == PydanticObjectId(creator_id)
        ).to_list()
        return [TaskService._enrich_task_response(task) for task in tasks]
    
    @staticmethod
    async def get_stats(user_id: Optional[str] = None) -> TaskStats:
        """Get task statistics, optionally filtered by user."""
        query = Task.find_all() if not user_id else Task.find(
            Task.assigned_to == PydanticObjectId(user_id)
        )
        
        tasks = await query.to_list()
        
        # Calculate statistics
        total = len(tasks)
        by_status = {}
        by_priority = {}
        overdue = 0
        completed_today = 0
        assigned_to_me = 0
        
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        
        for task in tasks:
            # Count by status
            by_status[task.status] = by_status.get(task.status, 0) + 1
            
            # Count by priority
            by_priority[task.priority] = by_priority.get(task.priority, 0) + 1
            
            # Count overdue
            if task.due_date and task.due_date < datetime.utcnow() and task.status not in ["completed", "cancelled"]:
                overdue += 1
            
            # Count completed today
            if task.completed_at and task.completed_at >= today_start:
                completed_today += 1
            
            # Count assigned to user
            if user_id and task.assigned_to and str(task.assigned_to) == user_id:
                assigned_to_me += 1
        
        return TaskStats(
            total=total,
            by_status=by_status,
            by_priority=by_priority,
            overdue=overdue,
            completed_today=completed_today,
            assigned_to_me=assigned_to_me if user_id else 0,
        )
    
    @staticmethod
    async def lock_task(task_id: str, user_id: str) -> bool:
        """Lock task for editing by a user."""
        task = await Task.get(task_id)
        if not task:
            return False
        
        # Check if already locked by another user
        if task.locked_by and str(task.locked_by) != user_id:
            # Check if lock is still valid (5 minutes)
            if task.locked_at and (datetime.utcnow() - task.locked_at) < timedelta(minutes=5):
                return False
        
        # Lock task
        await task.update({
            "$set": {
                "locked_by": PydanticObjectId(user_id),
                "locked_at": datetime.utcnow(),
            }
        })
        return True
    
    @staticmethod
    async def unlock_task(task_id: str, user_id: str) -> bool:
        """Unlock task after editing."""
        task = await Task.get(task_id)
        if not task:
            return False
        
        # Only unlock if locked by this user
        if task.locked_by and str(task.locked_by) == user_id:
            await task.update({
                "$set": {
                    "locked_by": None,
                    "locked_at": None,
                }
            })
            return True
        return False
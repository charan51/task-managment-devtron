from fastapi import APIRouter, HTTPException, Depends, Query, status
from typing import Optional

from app.taskmanagement.service import TaskService
from app.taskmanagement.schemas import (
    TaskCreate,
    TaskUpdate,
    TaskAssign,
    TaskComplete,
    TaskResponse,
    TaskHistoryResponse,
    TaskFilterParams,
    TaskStats,
)
from app.core.security import get_current_user

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    data: TaskCreate,
    current_user=Depends(get_current_user),
):
    """Create a new task.
    
    Implements:
    - Task creation with validation
    - User validation for creator and assignee
    - Automatic history tracking
    - Priority and status validation
    """
    try:
        return await TaskService.create(data, str(current_user["id"]))
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create task: {str(e)}",
        )


@router.get("/", response_model=list[TaskResponse])
async def list_tasks(
    status_filter: Optional[list[str]] = Query(None, alias="status"),
    priority_filter: Optional[list[str]] = Query(None, alias="priority"),
    assigned_to: Optional[str] = Query(None),
    created_by: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    due_date_from: Optional[str] = Query(None),
    due_date_to: Optional[str] = Query(None),
    is_overdue: Optional[bool] = Query(None),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user=Depends(get_current_user),
):
    """List tasks with filtering and search.
    
    Implements:
    - Filter by status (multiple selection with checkboxes)
    - Filter by priority (multiple selection with color coding)
    - Filter by assignee (specific team member)
    - Filter by creator
    - Search in title and description
    - Filter by due date range
    - Filter overdue tasks
    - Pagination support
    - Order by priority (highest first) when multiple filters applied
    - Clear all filters functionality (handled client-side)
    """
    try:
        from datetime import datetime
        
        filters = TaskFilterParams(
            status=status_filter,
            priority=priority_filter,
            assigned_to=assigned_to,
            created_by=created_by,
            search=search,
            due_date_from=datetime.fromisoformat(due_date_from) if due_date_from else None,
            due_date_to=datetime.fromisoformat(due_date_to) if due_date_to else None,
            is_overdue=is_overdue,
            skip=skip,
            limit=limit,
        )
        return await TaskService.get_all(filters, str(current_user["id"]))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list tasks: {str(e)}",
        )


@router.get("/stats", response_model=TaskStats)
async def get_task_stats(
    user_id: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
):
    """Get task statistics.
    
    Implements:
    - Total task count
    - Count by status
    - Count by priority
    - Overdue task count
    - Tasks completed today
    - Tasks assigned to user
    """
    try:
        return await TaskService.get_stats(user_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get task stats: {str(e)}",
        )


@router.get("/by-assignee/{assignee_id}", response_model=list[TaskResponse])
async def get_tasks_by_assignee(
    assignee_id: str,
    current_user=Depends(get_current_user),
):
    """Get all tasks assigned to a specific user.
    
    Implements:
    - Filter tasks by assignee
    - Display only tasks assigned to selected team member
    """
    try:
        return await TaskService.get_by_assignee(assignee_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tasks by assignee: {str(e)}",
        )


@router.get("/by-creator/{creator_id}", response_model=list[TaskResponse])
async def get_tasks_by_creator(
    creator_id: str,
    current_user=Depends(get_current_user),
):
    """Get all tasks created by a specific user."""
    try:
        return await TaskService.get_by_creator(creator_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get tasks by creator: {str(e)}",
        )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: str,
    current_user=Depends(get_current_user),
):
    """Get task details by ID.
    
    Implements:
    - View task details
    - Display all task information (title, description, priority, due date, status)
    - Show priority with color coding
    - Show if task is overdue
    - Show lock status if being edited
    """
    try:
        task = await TaskService.get_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found",
            )
        return task
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get task: {str(e)}",
        )


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: str,
    data: TaskUpdate,
    current_user=Depends(get_current_user),
):
    """Update task details.
    
    Implements:
    - Edit task title, description, priority, and due date
    - Pre-populate form with current values
    - Validate required fields (title) before saving
    - Show 'Unsaved changes' indicator (handled client-side)
    - Display success notification after save (handled client-side)
    - Optimistic locking with version numbers
    - Conflict detection before save
    - Show 'Currently being edited by [User Name]' if locked
    - Track all changes in history
    """
    try:
        return await TaskService.update(task_id, data, str(current_user["id"]))
    except ValueError as e:
        error_msg = str(e)
        if "version" in error_msg.lower() or "modified" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=error_msg,
            )
        elif "locked" in error_msg.lower() or "edited" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail=error_msg,
            )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_msg)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update task: {str(e)}",
        )


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: str,
    current_user=Depends(get_current_user),
):
    """Delete a task.
    
    Implements:
    - Task deletion
    - History tracking of deletion
    """
    try:
        deleted = await TaskService.delete(task_id, str(current_user["id"]))
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task {task_id} not found",
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete task: {str(e)}",
        )


@router.post("/{task_id}/assign", response_model=TaskResponse)
async def assign_task(
    task_id: str,
    data: TaskAssign,
    current_user=Depends(get_current_user),
):
    """Assign task to a user.
    
    Implements:
    - Task assignment
    - User validation
    - History tracking
    - Optimistic locking
    """
    try:
        return await TaskService.assign(task_id, data, str(current_user["id"]))
    except ValueError as e:
        error_msg = str(e)
        if "version" in error_msg.lower() or "modified" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=error_msg,
            )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_msg)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to assign task: {str(e)}",
        )


@router.post("/{task_id}/complete", response_model=TaskResponse)
async def complete_task(
    task_id: str,
    data: TaskComplete,
    current_user=Depends(get_current_user),
):
    """Mark task as completed.
    
    Implements:
    - Task completion
    - Status change to 'completed'
    - Set completion timestamp
    - History tracking
    - Optimistic locking
    """
    try:
        return await TaskService.complete(task_id, data, str(current_user["id"]))
    except ValueError as e:
        error_msg = str(e)
        if "version" in error_msg.lower() or "modified" in error_msg.lower():
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=error_msg,
            )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=error_msg)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to complete task: {str(e)}",
        )


@router.get("/{task_id}/history", response_model=list[TaskHistoryResponse])
async def get_task_history(
    task_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user=Depends(get_current_user),
):
    """Get task change history.
    
    Implements:
    - Display task activity timeline and history
    - Show all changes with timestamps
    - Format timestamps as relative time (e.g., '2 hours ago')
    - Pagination support for large history
    - Track who made each change
    - Show field-level changes (old value → new value)
    """
    try:
        return await TaskService.get_history(task_id, skip, limit)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get task history: {str(e)}",
        )


@router.post("/{task_id}/lock", status_code=status.HTTP_204_NO_CONTENT)
async def lock_task(
    task_id: str,
    current_user=Depends(get_current_user),
):
    """Lock task for editing.
    
    Implements:
    - Prevent concurrent edits
    - Lock expires after 5 minutes
    - Show who is currently editing
    """
    try:
        locked = await TaskService.lock_task(task_id, str(current_user["id"]))
        if not locked:
            raise HTTPException(
                status_code=status.HTTP_423_LOCKED,
                detail="Task is currently being edited by another user",
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to lock task: {str(e)}",
        )


@router.post("/{task_id}/unlock", status_code=status.HTTP_204_NO_CONTENT)
async def unlock_task(
    task_id: str,
    current_user=Depends(get_current_user),
):
    """Unlock task after editing.
    
    Implements:
    - Release edit lock
    - Allow other users to edit
    """
    try:
        unlocked = await TaskService.unlock_task(task_id, str(current_user["id"]))
        if not unlocked:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Task is not locked by current user",
            )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to unlock task: {str(e)}",
        )
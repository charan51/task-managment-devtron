"""
API endpoints for Onboarding.
"""
from typing import List, Optional
from fastapi import APIRouter, HTTPException, Depends, Query
from app.core.security import get_current_user

from .models import OnboardingTask
from .schemas import (
    OnboardingTaskCreate,
    OnboardingTaskUpdate,
    OnboardingTaskStatusUpdate,
    OnboardingTaskResponse,
    OnboardingTaskAuditResponse,
)
from .service import OnboardingTaskService
from .status import OnboardingTaskStatus, get_valid_actions


router = APIRouter(prefix="/api/onboarding", tags=["Onboarding"])


def _to_response(entity: OnboardingTask) -> OnboardingTaskResponse:
    """Convert entity to response with available actions."""
    response = OnboardingTaskResponse(
        _id=str(entity.id),
        status=entity.status,
        **{k: v for k, v in entity.model_dump().items() if k not in ["id", "status"]},
        available_actions=get_valid_actions(entity.status),
    )
    return response


@router.post("/", response_model=OnboardingTaskResponse, status_code=201)
async def create(
    data: OnboardingTaskCreate,
    current_user = Depends(get_current_user),
):
    """Create a new OnboardingTask."""
    entity = await OnboardingTaskService.create(data, created_by=str(current_user.id))
    return _to_response(entity)


@router.get("/", response_model=List[OnboardingTaskResponse])
async def list_all(
    status: OnboardingTaskStatus | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
):
    """List all OnboardingTasks with optional status filter."""
    entities = await OnboardingTaskService.get_all(status=status, skip=skip, limit=limit)
    return [_to_response(e) for e in entities]


@router.get("/{id}", response_model=OnboardingTaskResponse)
async def get_by_id(id: str):
    """Get OnboardingTask by ID."""
    entity = await OnboardingTaskService.get_by_id(id)
    if not entity:
        raise HTTPException(status_code=404, detail="OnboardingTask not found")
    return _to_response(entity)


@router.put("/{id}", response_model=OnboardingTaskResponse)
async def update(
    id: str,
    data: OnboardingTaskUpdate,
    current_user = Depends(get_current_user),
):
    """Update OnboardingTask fields (not status)."""
    entity = await OnboardingTaskService.update(id, data, updated_by=str(current_user.id))
    if not entity:
        raise HTTPException(status_code=404, detail="OnboardingTask not found")
    return _to_response(entity)


@router.post("/{id}/action", response_model=OnboardingTaskResponse)
async def perform_action(
    id: str,
    data: OnboardingTaskStatusUpdate,
    current_user = Depends(get_current_user),
):
    """
    Perform an action on OnboardingTask (triggers status transition).
    
    Available actions depend on current status.
    Use GET /{id} to see available_actions for the entity.
    """
    try:
        entity = await OnboardingTaskService.perform_action(
            id=id,
            action=data.action,
            performed_by=str(current_user.id),
            notes=data.notes,
        )
        return _to_response(entity)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/{id}/audit", response_model=List[OnboardingTaskAuditResponse])
async def get_audit_trail(id: str):
    """Get audit trail for OnboardingTask."""
    entries = await OnboardingTaskService.get_audit_trail(id)
    return entries


@router.delete("/{id}", status_code=204)
async def delete(id: str):
    """Delete OnboardingTask (only if in draft status)."""
    try:
        success = await OnboardingTaskService.delete(id)
        if not success:
            raise HTTPException(status_code=404, detail="OnboardingTask not found")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

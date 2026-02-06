"""
AuditLog Router - FastAPI endpoints
"""
from typing import Optional
from fastapi import APIRouter, HTTPException, Query, Depends

from app.auditlog.models import AuditLog
from app.auditlog.schemas import (
    AuditLogCreate,
    AuditLogUpdate,
    AuditLogResponse,
    AuditLogListResponse
)
from app.auditlog.service import AuditLogService
from app.core.security import get_current_user

router = APIRouter(prefix="/auditlog", tags=["AuditLog"])


@router.post("", response_model=AuditLogResponse, status_code=201)
async def create_auditlog(
    data: AuditLogCreate,
    current_user: dict = Depends(get_current_user)
):
    """Create a new auditlog."""
    try:
        auditlog = await AuditLogService.create(data)
        return AuditLogResponse.model_validate(auditlog)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create auditlog: {str(e)}")


@router.get("", response_model=AuditLogListResponse)
async def list_auditlogs(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None),
    current_user: dict = Depends(get_current_user)
):
    """List auditlogs with pagination and search."""
    try:
        items, total = await AuditLogService.list(skip=skip, limit=limit, search=search)
        
        page = (skip // limit) + 1 if limit > 0 else 1
        pages = (total + limit - 1) // limit if limit > 0 else 1
        
        return AuditLogListResponse(
            items=[AuditLogResponse.model_validate(item) for item in items],
            total=total,
            page=page,
            page_size=limit,
            pages=pages
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to list auditlogs: {str(e)}")


@router.get("/{id}", response_model=AuditLogResponse)
async def get_auditlog(
    id: str,
    current_user: dict = Depends(get_current_user)
):
    """Get auditlog by ID."""
    auditlog = await AuditLogService.get_by_id(id)
    if not auditlog:
        raise HTTPException(status_code=404, detail="AuditLog not found")
    
    return AuditLogResponse.model_validate(auditlog)


@router.put("/{id}", response_model=AuditLogResponse)
async def update_auditlog(
    id: str,
    data: AuditLogUpdate,
    current_user: dict = Depends(get_current_user)
):
    """Update auditlog."""
    auditlog = await AuditLogService.update(id, data)
    if not auditlog:
        raise HTTPException(status_code=404, detail="AuditLog not found")
    
    return AuditLogResponse.model_validate(auditlog)


@router.delete("/{id}", status_code=204)
async def delete_auditlog(
    id: str,
    current_user: dict = Depends(get_current_user)
):
    """Delete auditlog."""
    deleted = await AuditLogService.delete(id)
    if not deleted:
        raise HTTPException(status_code=404, detail="AuditLog not found")
    
    return None

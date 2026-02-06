"""
Pydantic schemas for Onboarding.
"""
from datetime import datetime, date
from typing import List, Optional
from pydantic import BaseModel, Field

from .status import OnboardingTaskStatus


class OnboardingTaskCreate(BaseModel):
    """Schema for creating a new OnboardingTask."""
    
    employee_id: str
    task_type: str
    title: str
    description: str | None = None
    due_date: date
    assigned_to: str | None = None
    dependencies: List[str] | None = None
    documents: List[str] | None = None
    completed_at: datetime | None = None
    completed_by: str | None = None


class OnboardingTaskUpdate(BaseModel):
    """Schema for updating an existing OnboardingTask."""
    
    employee_id: str | None = None
    task_type: str | None = None
    title: str | None = None
    description: str | None = None
    due_date: date | None = None
    assigned_to: str | None = None
    dependencies: List[str] | None = None
    documents: List[str] | None = None
    completed_at: datetime | None = None
    completed_by: str | None = None


class OnboardingTaskStatusUpdate(BaseModel):
    """Schema for updating OnboardingTask status."""
    
    action: str = Field(..., description="Action to perform")
    notes: str | None = Field(None, description="Notes about the action")


class OnboardingTaskResponse(BaseModel):
    """Response schema for OnboardingTask."""
    
    id: str = Field(alias="_id")
    status: OnboardingTaskStatus
    employee_id: str | None = None
    task_type: str | None = None
    title: str | None = None
    description: str | None = None
    due_date: date | None = None
    assigned_to: str | None = None
    dependencies: List[str] | None = None
    documents: List[str] | None = None
    completed_at: datetime | None = None
    completed_by: str | None = None
    created_at: datetime
    updated_at: datetime
    created_by: str | None = None
    updated_by: str | None = None
    
    # Available actions for current status
    available_actions: List[str] = []
    
    class Config:
        populate_by_name = True
        from_attributes = True


class OnboardingTaskAuditResponse(BaseModel):
    """Response schema for audit entries."""
    
    id: str = Field(alias="_id")
    from_status: OnboardingTaskStatus | None = None
    to_status: OnboardingTaskStatus
    action: str
    performed_by: str
    performed_at: datetime
    notes: str | None = None
    
    class Config:
        populate_by_name = True
        from_attributes = True

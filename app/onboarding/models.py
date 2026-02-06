"""
OnboardingTask model for Onboarding.
"""
from datetime import datetime, date
from typing import List, Optional
from beanie import Document, PydanticObjectId
from pydantic import Field

from .status import OnboardingTaskStatus


class OnboardingTaskAuditEntry(Document):
    """Audit trail entry for OnboardingTask status changes."""
    
    onboarding_id: PydanticObjectId
    from_status: OnboardingTaskStatus | None = None
    to_status: OnboardingTaskStatus
    action: str
    performed_by: str
    performed_at: datetime = Field(default_factory=datetime.utcnow)
    notes: str | None = None
    
    class Settings:
        name = "onboarding_audit"


class OnboardingTask(Document):
    """
    OnboardingTask document model for Onboarding.
    
    Includes status tracking and audit trail.
    """
    
    # Status field
    status: OnboardingTaskStatus = OnboardingTaskStatus.NOT_STARTED
    
    # Entity fields
    employee_id: str  # Reference to new employee
    task_type: str  # Type of onboarding task
    title: str  # Task title
    description: str | None = ""  # Task description
    due_date: date  # Due date
    assigned_to: str | None = ""  # Person responsible
    dependencies: List[str] | None = []  # Task IDs that must complete first
    documents: List[str] | None = []  # Attached document IDs
    completed_at: datetime | None = None  # Completion timestamp
    completed_by: str | None = ""  # Who completed the task
    
    # Timestamps
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    created_by: str | None = None
    updated_by: str | None = None
    
    class Settings:
        name = "onboarding"
    
    async def transition_to(
        self, 
        new_status: OnboardingTaskStatus, 
        action: str,
        performed_by: str,
        notes: str | None = None
    ) -> "OnboardingTask":
        """
        Transition to a new status with audit trail.
        
        Args:
            new_status: Target status
            action: Action name that triggered the transition
            performed_by: User ID who performed the action
            notes: Optional notes about the transition
        
        Returns:
            Updated entity
        
        Raises:
            ValueError: If transition is not valid
        """
        from .status import can_transition
        
        if not can_transition(self.status, new_status):
            raise ValueError(
                f"Cannot transition from {self.status.value} to {new_status.value}"
            )
        
        old_status = self.status
        self.status = new_status
        self.updated_at = datetime.utcnow()
        self.updated_by = performed_by
        
        # Create audit entry
        audit = OnboardingTaskAuditEntry(
            onboarding_id=self.id,
            from_status=old_status,
            to_status=new_status,
            action=action,
            performed_by=performed_by,
            notes=notes,
        )
        await audit.insert()
        
        # Save entity
        await self.save()
        
        return self

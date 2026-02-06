"""
Service layer for Onboarding.

Handles business logic and state transitions.
"""
from datetime import datetime
from typing import List, Optional
from beanie import PydanticObjectId

from .models import OnboardingTask, OnboardingTaskAuditEntry
from .schemas import OnboardingTaskCreate, OnboardingTaskUpdate, OnboardingTaskStatusUpdate
from .status import OnboardingTaskStatus, get_valid_actions, get_action_target, can_transition


class OnboardingTaskService:
    """Service for OnboardingTask operations."""
    
    @staticmethod
    async def create(data: OnboardingTaskCreate, created_by: str) -> OnboardingTask:
        """Create a new OnboardingTask."""
        entity = OnboardingTask(
            **data.model_dump(),
            created_by=created_by,
            updated_by=created_by,
        )
        await entity.insert()
        
        # Create initial audit entry
        audit = OnboardingTaskAuditEntry(
            onboarding_id=entity.id,
            to_status=entity.status,
            action="create",
            performed_by=created_by,
            notes="Created",
        )
        await audit.insert()
        
        return entity
    
    @staticmethod
    async def get_by_id(id: str) -> OnboardingTask | None:
        """Get OnboardingTask by ID."""
        return await OnboardingTask.get(id)
    
    @staticmethod
    async def get_all(
        status: OnboardingTaskStatus | None = None,
        skip: int = 0,
        limit: int = 100,
    ) -> List[OnboardingTask]:
        """Get all OnboardingTasks with optional filtering."""
        query = OnboardingTask.find()
        if status:
            query = query.find(OnboardingTask.status == status)
        return await query.skip(skip).limit(limit).to_list()
    
    @staticmethod
    async def update(
        id: str,
        data: OnboardingTaskUpdate,
        updated_by: str,
    ) -> OnboardingTask | None:
        """Update OnboardingTask fields (not status)."""
        entity = await OnboardingTask.get(id)
        if not entity:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(entity, key, value)
        
        entity.updated_at = datetime.utcnow()
        entity.updated_by = updated_by
        await entity.save()
        
        return entity
    
    @staticmethod
    async def perform_action(
        id: str,
        action: str,
        performed_by: str,
        notes: str | None = None,
    ) -> OnboardingTask:
        """
        Perform an action on OnboardingTask, triggering a status transition.
        
        Args:
            id: Entity ID
            action: Action to perform (e.g., "approve", "reject")
            performed_by: User performing the action
            notes: Optional notes
        
        Returns:
            Updated entity
        
        Raises:
            ValueError: If entity not found or action not valid
        """
        entity = await OnboardingTask.get(id)
        if not entity:
            raise ValueError(f"OnboardingTask not found: {id}")
        
        # Get target status for this action
        target_status = get_action_target(entity.status, action)
        if not target_status:
            valid = get_valid_actions(entity.status)
            raise ValueError(
                f"Action '{action}' not valid for status '{entity.status.value}'. "
                f"Valid actions: {valid}"
            )
        
        # Perform transition
        await entity.transition_to(
            new_status=target_status,
            action=action,
            performed_by=performed_by,
            notes=notes,
        )
        
        return entity
    
    @staticmethod
    async def get_audit_trail(id: str) -> List[OnboardingTaskAuditEntry]:
        """Get audit trail for an OnboardingTask."""
        return await OnboardingTaskAuditEntry.find(
            OnboardingTaskAuditEntry.onboarding_id == PydanticObjectId(id)
        ).sort("-performed_at").to_list()
    
    @staticmethod
    async def delete(id: str) -> bool:
        """Delete OnboardingTask (only if in draft status)."""
        entity = await OnboardingTask.get(id)
        if not entity:
            return False
        
        if entity.status != OnboardingTaskStatus.NOT_STARTED:
            raise ValueError(
                f"Cannot delete OnboardingTask in status '{entity.status.value}'. "
                f"Only draft items can be deleted."
            )
        
        await entity.delete()
        return True

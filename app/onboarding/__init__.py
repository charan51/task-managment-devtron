"""
Onboarding Module.

Provides workflow management with:
- State machine for status transitions
- Audit trail for all changes
- CRUD operations
"""
from .models import OnboardingTask, OnboardingTaskAuditEntry
from .schemas import (
    OnboardingTaskCreate,
    OnboardingTaskUpdate,
    OnboardingTaskStatusUpdate,
    OnboardingTaskResponse,
    OnboardingTaskAuditResponse,
)
from .service import OnboardingTaskService
from .status import OnboardingTaskStatus, get_valid_actions, can_transition

__all__ = [
    "OnboardingTask",
    "OnboardingTaskAuditEntry",
    "OnboardingTaskCreate",
    "OnboardingTaskUpdate",
    "OnboardingTaskStatusUpdate",
    "OnboardingTaskResponse",
    "OnboardingTaskAuditResponse",
    "OnboardingTaskService",
    "OnboardingTaskStatus",
    "get_valid_actions",
    "can_transition",
]

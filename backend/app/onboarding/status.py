"""
Status enum and state machine for Onboarding.

Defines valid statuses and allowed transitions.
"""
from enum import Enum
from typing import Dict, List, Tuple


class OnboardingTaskStatus(str, Enum):
    """Valid statuses for OnboardingTask."""
    
    NOT_STARTED = "not_started"
    IN_PROGRESS = "in_progress"
    PENDING_REVIEW = "pending_review"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    BLOCKED = "blocked"


# State machine: maps current status to list of (target_status, action_name)
VALID_TRANSITIONS: Dict[OnboardingTaskStatus, List[Tuple[str, str]]] = {
        OnboardingTaskStatus.NOT_STARTED: [("in_progress", "start"), ("skipped", "skip")],
        OnboardingTaskStatus.IN_PROGRESS: [("pending_review", "submit"), ("completed", "complete")],
        OnboardingTaskStatus.PENDING_REVIEW: [("completed", "approve"), ("in_progress", "reject")],
        OnboardingTaskStatus.BLOCKED: [("not_started", "unblock")],
    }


def can_transition(current: OnboardingTaskStatus, target: OnboardingTaskStatus) -> bool:
    """Check if transition from current to target status is valid."""
    valid = VALID_TRANSITIONS.get(current, [])
    return any(t[0] == target.value for t in valid)


def get_valid_actions(current: OnboardingTaskStatus) -> List[str]:
    """Get list of valid actions for current status."""
    valid = VALID_TRANSITIONS.get(current, [])
    return [t[1] for t in valid]


def get_action_target(current: OnboardingTaskStatus, action: str) -> OnboardingTaskStatus | None:
    """Get the target status for an action from current status."""
    valid = VALID_TRANSITIONS.get(current, [])
    for target, act in valid:
        if act == action:
            return OnboardingTaskStatus(target)
    return None


# Status descriptions for UI
STATUS_DESCRIPTIONS = {
    OnboardingTaskStatus.NOT_STARTED: "Task not yet started",
    OnboardingTaskStatus.IN_PROGRESS: "Task in progress",
    OnboardingTaskStatus.PENDING_REVIEW: "Awaiting review/verification",
    OnboardingTaskStatus.COMPLETED: "Task completed",
    OnboardingTaskStatus.SKIPPED: "Task skipped",
    OnboardingTaskStatus.BLOCKED: "Task blocked by dependency",
}

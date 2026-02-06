"""
AuditLog Model - Beanie ODM
"""
from datetime import datetime
from typing import Optional, List
from beanie import Document
from pydantic import Field
from bson import ObjectId


class AuditLog(Document):
    """AuditLog document model."""
    user_id: Optional[str] = None  # User who performed the action
    action: str  # Action performed: login, logout, create_task, update_task, delete_task, role_change, etc.
    entity_type: Optional[str] = None  # Entity affected: User, Task
    entity_id: Optional[str] = None  # ID of affected entity
    details: Optional[str] = None  # Additional action details
    ip_address: Optional[str] = None  # User IP address
    user_agent: Optional[str] = None  # User browser/client info
    created_at: datetime  # Action timestamp
    user_id: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    
    class Settings:
        name = "auditlog"
        
    class Config:
        json_schema_extra = {
            "example": {
                    "user_id": "example_user_id",
                    "action": "example_action",
                    "entity_type": "example_entity_type",
                    "entity_id": "example_entity_id",
                    "details": "example_details",
                    "ip_address": "example_ip_address",
                    "user_agent": "example_user_agent"
                }
        }

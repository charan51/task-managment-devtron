"""
AuditLog Schemas - Pydantic models for validation
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


class AuditLogCreate(BaseModel):
    """Schema for creating AuditLog."""
    user_id: Optional[str] = None
    action: str
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: datetime
    user_id: Optional[str] = None
    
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


class AuditLogUpdate(BaseModel):
    """Schema for updating AuditLog."""
    user_id: Optional[str] = None
    action: Optional[str] = None
    entity_type: Optional[str] = None
    entity_id: Optional[str] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    created_at: Optional[datetime] = None
    user_id: Optional[str] = None


class AuditLogResponse(BaseModel):
    """Schema for AuditLog response."""
    id: str
    user_id: str
    action: str
    entity_type: str
    entity_id: str
    details: str
    ip_address: str
    user_agent: str
    created_at: datetime
    user_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class AuditLogListResponse(BaseModel):
    """Schema for paginated AuditLog list."""
    items: List[AuditLogResponse]
    total: int
    page: int
    page_size: int
    pages: int

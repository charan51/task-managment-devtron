"""
AuditLog Service - Business logic layer
"""
from typing import List, Optional
from beanie import PydanticObjectId
from beanie.operators import In, RegEx

from app.auditlog.models import AuditLog
from app.auditlog.schemas import AuditLogCreate, AuditLogUpdate



class AuditLogService:
    """Service class for AuditLog operations."""
    
    @staticmethod
    async def create(data: AuditLogCreate) -> AuditLog:
        """
        Create a new auditlog.
        
        Args:
            data: AuditLog creation data
            
        Returns:
            Created auditlog
            
        Raises:
            ValueError: If validation fails
        """
        auditlog = AuditLog(**data.model_dump())
        await auditlog.insert()
        return auditlog
    
    @staticmethod
    async def get_by_id(id: str) -> Optional[AuditLog]:
        """
        Get auditlog by ID.
        
        Args:
            id: AuditLog ID
            
        Returns:
            AuditLog if found, None otherwise
        """
        try:
            return await AuditLog.get(PydanticObjectId(id))
        except Exception:
            return None
    
    @staticmethod
    async def list(
        skip: int = 0,
        limit: int = 100,
        search: Optional[str] = None
    ) -> tuple[List[AuditLog], int]:
        """
        List auditlogs with pagination.
        
        Args:
            skip: Number of items to skip
            limit: Maximum number of items to return
            search: Optional search query
            
        Returns:
            Tuple of (auditlog list, total count)
        """
        query = {}
        
        if search:
            # Search across text fields
            query = {"$or": [{"id": RegEx(search, "i")}, {"user_id": RegEx(search, "i")}, {"action": RegEx(search, "i")}, {"entity_type": RegEx(search, "i")}, {"entity_id": RegEx(search, "i")}, {"details": RegEx(search, "i")}, {"ip_address": RegEx(search, "i")}, {"user_agent": RegEx(search, "i")}]}
        
        items = await AuditLog.find(query).skip(skip).limit(limit).to_list()
        total = await AuditLog.find(query).count()
        
        return items, total
    
    @staticmethod
    async def update(id: str, data: AuditLogUpdate) -> Optional[AuditLog]:
        """
        Update auditlog.
        
        Args:
            id: AuditLog ID
            data: Update data
            
        Returns:
            Updated auditlog if found, None otherwise
        """
        auditlog = await AuditLogService.get_by_id(id)
        if not auditlog:
            return None
        
        update_data = data.model_dump(exclude_unset=True)
        if update_data:
            await auditlog.set(update_data)
        
        return auditlog
    
    @staticmethod
    async def delete(id: str) -> bool:
        """
        Delete auditlog.
        
        Args:
            id: AuditLog ID
            
        Returns:
            True if deleted, False if not found
        """
        auditlog = await AuditLogService.get_by_id(id)
        if not auditlog:
            return False
        
        await auditlog.delete()
        return True
    
    @staticmethod
    async def exists(id: str) -> bool:
        """
        Check if auditlog exists.
        
        Args:
            id: AuditLog ID
            
        Returns:
            True if exists, False otherwise
        """
        return await AuditLogService.get_by_id(id) is not None

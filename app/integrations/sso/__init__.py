"""
SSO Integration Module.

Usage:
    from app.integrations.sso import get_client
    
    client = get_client()
    result = await client.some_operation(data)
    
    if result.get("_mock"):
        print("Warning: Using mock data")
"""
from .factory import get_sso_client, get_client
from .base_client import BaseSSOClient
from .config import settings

__all__ = [
    "get_sso_client",
    "get_client",
    "BaseSSOClient",
    "settings",
]

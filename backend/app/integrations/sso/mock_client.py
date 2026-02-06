"""
Mock client for SSO integration.

IMPORTANT: This is for TESTING and DEVELOPMENT only.
All responses are clearly marked as mock data.
"""
from datetime import datetime
from typing import Optional
from .base_client import BaseSSOClient


class MockSSOClient(BaseSSOClient):
    """
    Mock implementation of SSO client.
    
    Use this for:
    - Local development
    - Unit testing
    - Integration testing without external dependencies
    
    IMPORTANT: All responses include _mock=True flag.
    """
    
    _is_mock = True  # REQUIRED: Identifies this as mock

    async def validate_token(self, str) -> dict | None:
        """
        Mock implementation of validate sso token.
        
        Returns mock data for testing purposes.
        """
        print(f"[MOCK SSO] validate_token called")
        return {
            "_mock": True,
            "_warning": "This is mock data. Configure SSO_* env vars for production.",
            "id": "mock-id-12345",
            "status": "completed",
            "data": None
        }

    async def get_user_info(self, str) -> dict | None:
        """
        Mock implementation of get user info from sso.
        
        Returns mock data for testing purposes.
        """
        print(f"[MOCK SSO] get_user_info called")
        return {
            "_mock": True,
            "_warning": "This is mock data. Configure SSO_* env vars for production.",
            "id": "mock-id-12345",
            "status": "completed",
            "data": None
        }

    async def create_session(self, data: dict) -> dict:
        """
        Mock implementation of create sso session.
        
        Returns mock data for testing purposes.
        """
        print(f"[MOCK SSO] create_session called")
        return {
            "_mock": True,
            "_warning": "This is mock data. Configure SSO_* env vars for production.",
            "id": "mock-id-12345",
            "status": "success",
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def logout(self, str) -> bool:
        """
        Mock implementation of invalidate sso session.
        
        Returns mock data for testing purposes.
        """
        print(f"[MOCK SSO] logout called")
        return True


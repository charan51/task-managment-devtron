"""
Production client for SSO integration.

IMPORTANT: This client raises NotImplementedError until properly implemented.
This ensures no hallucinated functionality is used in production.
"""
import httpx
from typing import Optional
from datetime import datetime

from .base_client import BaseSSOClient
from .config import settings


class SSOClient(BaseSSOClient):
    """
    Production implementation of SSO client.
    
    IMPORTANT: Methods raise NotImplementedError until implemented.
    This prevents accidental use of non-functional code.
    
    To implement:
    1. Set SSO_* environment variables
    2. Implement each method with actual API calls
    3. Add proper error handling
    4. Add logging and monitoring
    """
    
    _is_mock = False
    
    def __init__(self):
        if not settings.is_configured:
            raise ValueError(
                f"SSO integration not configured. "
                f"Set SSO_* environment variables."
            )
        
        self.base_url = settings.SSO_ISSUER_URL
        self.api_key = settings.SSO_CLIENT_ID
        self._client = httpx.AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_key}"}
        )

    async def validate_token(self, str) -> dict | None:
        """
        Validate SSO token.
        
        TODO: Implement actual SSO API call.
        """
        raise NotImplementedError(
            f"SSO validate_token not yet implemented. "
            f"Configure SSO_* environment variables and implement this method."
        )

    async def get_user_info(self, str) -> dict | None:
        """
        Get user info from SSO.
        
        TODO: Implement actual SSO API call.
        """
        raise NotImplementedError(
            f"SSO get_user_info not yet implemented. "
            f"Configure SSO_* environment variables and implement this method."
        )

    async def create_session(self, data: dict) -> dict:
        """
        Create SSO session.
        
        TODO: Implement actual SSO API call.
        """
        raise NotImplementedError(
            f"SSO create_session not yet implemented. "
            f"Configure SSO_* environment variables and implement this method."
        )

    async def logout(self, str) -> bool:
        """
        Invalidate SSO session.
        
        TODO: Implement actual SSO API call.
        """
        raise NotImplementedError(
            f"SSO logout not yet implemented. "
            f"Configure SSO_* environment variables and implement this method."
        )

    
    async def close(self):
        """Close the HTTP client."""
        await self._client.aclose()

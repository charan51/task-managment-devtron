"""
Abstract base client for SSO integration.

This defines the interface that all implementations must follow.
"""
from abc import ABC, abstractmethod
from typing import Optional
from datetime import datetime


class BaseSSOClient(ABC):
    """
    Abstract base class for SSO integration.
    
    All implementations (mock and production) must implement these methods.
    """
    
    # Flag to identify if this is a mock implementation
    _is_mock: bool = False

    @abstractmethod
    async def validate_token(self, str) -> dict | None:
        """
        Validate SSO token.
        
        Args:
            str: Operation input
        
        Returns:
            dict | None: Operation result
        """
        pass

    @abstractmethod
    async def get_user_info(self, str) -> dict | None:
        """
        Get user info from SSO.
        
        Args:
            str: Operation input
        
        Returns:
            dict | None: Operation result
        """
        pass

    @abstractmethod
    async def create_session(self, data: dict) -> dict:
        """
        Create SSO session.
        
        Args:
            data: Operation input
        
        Returns:
            dict: Operation result
        """
        pass

    @abstractmethod
    async def logout(self, str) -> bool:
        """
        Invalidate SSO session.
        
        Args:
            str: Operation input
        
        Returns:
            bool: Operation result
        """
        pass

    
    @property
    def is_mock(self) -> bool:
        """Return True if this is a mock implementation."""
        return self._is_mock

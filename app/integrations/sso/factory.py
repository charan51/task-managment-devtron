"""
Client factory for SSO integration.

Returns the appropriate client based on configuration.
"""
from .config import settings
from .base_client import BaseSSOClient


def get_sso_client() -> BaseSSOClient:
    """
    Get the appropriate SSO client based on configuration.
    
    Returns:
        Mock client if SSO_USE_MOCK is True
        Production client otherwise (if configured)
    
    Raises:
        ValueError: If production client is requested but not configured
    """
    if settings.SSO_USE_MOCK:
        from .mock_client import MockSSOClient
        return MockSSOClient()
    
    if not settings.is_configured:
        raise ValueError(
            f"SSO integration not configured. "
            f"Either set SSO_USE_MOCK=true for mock client, "
            f"or configure SSO_* environment variables."
        )
    
    from .client import SSOClient
    return SSOClient()


# Convenience alias
get_client = get_sso_client

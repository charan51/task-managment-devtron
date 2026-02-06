"""
Configuration for SSO integration.

IMPORTANT: Set environment variables before using in production.
"""
from pydantic_settings import BaseSettings


class SSOSettings(BaseSettings):
    """Configuration for SSO integration."""
    
    # Set to True to use mock client (for development/testing)
    SSO_USE_MOCK: bool = True
    
    # API Configuration
    SSO_ISSUER_URL: str = ""
    SSO_CLIENT_ID: str = ""
    SSO_CLIENT_SECRET: str = ""
    SSO_REDIRECT_URI: str = ""
    
    class Config:
        env_file = ".env"
        case_sensitive = True
    
    @property
    def is_configured(self) -> bool:
        """Check if required environment variables are set."""
        return bool(
            self.SSO_ISSUER_URL and 
            self.SSO_CLIENT_ID
        )


settings = SSOSettings()

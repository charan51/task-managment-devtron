"""
Keycloak Authentication Integration
"""
import os
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from keycloak import KeycloakOpenID
from typing import Optional, Dict

# Initialize Keycloak client
keycloak_openid = KeycloakOpenID(
    server_url=os.getenv("KEYCLOAK_SERVER_URL", "http://localhost:8080/"),
    client_id=os.getenv("KEYCLOAK_CLIENT_ID", "autoagents-client"),
    realm_name=os.getenv("KEYCLOAK_REALM", "autoagents"),
    client_secret_key=os.getenv("KEYCLOAK_CLIENT_SECRET")
)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")


async def get_current_user(token: str = Depends(oauth2_scheme)) -> Dict:
    """
    Validate token and return user info.
    
    Raises:
        HTTPException: If token is invalid or expired
    """
    try:
        # Decode and verify token
        token_info = keycloak_openid.decode_token(
            token,
            key=keycloak_openid.public_key(),
            options={"verify_signature": True, "verify_aud": True, "verify_exp": True}
        )
        
        # Get user info
        userinfo = keycloak_openid.userinfo(token)
        
        return {
            "id": userinfo.get("sub"),
            "username": userinfo.get("preferred_username"),
            "email": userinfo.get("email"),
            "first_name": userinfo.get("given_name"),
            "last_name": userinfo.get("family_name"),
            "roles": token_info.get("realm_access", {}).get("roles", []),
            "token_info": token_info
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Could not validate credentials: {str(e)}",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def get_current_active_user(
    current_user: Dict = Depends(get_current_user)
) -> Dict:
    """Get current active user (additional validation can be added here)."""
    if not current_user.get("email_verified", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified"
        )
    return current_user


def require_role(required_role: str):
    """Dependency to require specific role."""
    async def role_checker(current_user: Dict = Depends(get_current_user)):
        roles = current_user.get("roles", [])
        if required_role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required role: {required_role}"
            )
        return current_user
    return role_checker

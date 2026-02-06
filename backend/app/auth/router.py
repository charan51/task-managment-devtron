"""
Authentication Router
"""
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from keycloak import KeycloakOpenID
import os

router = APIRouter(prefix="/auth", tags=["Authentication"])

keycloak_openid = KeycloakOpenID(
    server_url=os.getenv("KEYCLOAK_SERVER_URL", "http://localhost:8080/"),
    client_id=os.getenv("KEYCLOAK_CLIENT_ID", "autoagents-client"),
    realm_name=os.getenv("KEYCLOAK_REALM", "autoagents"),
    client_secret_key=os.getenv("KEYCLOAK_CLIENT_SECRET")
)


@router.post("/token")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """
    OAuth2 compatible token login endpoint.
    """
    try:
        # Get token from Keycloak
        token = keycloak_openid.token(
            username=form_data.username,
            password=form_data.password
        )
        
        return {
            "access_token": token["access_token"],
            "refresh_token": token["refresh_token"],
            "token_type": "bearer",
            "expires_in": token["expires_in"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/refresh")
async def refresh_token(refresh_token: str):
    """Refresh access token using refresh token."""
    try:
        token = keycloak_openid.refresh_token(refresh_token)
        return {
            "access_token": token["access_token"],
            "refresh_token": token["refresh_token"],
            "token_type": "bearer",
            "expires_in": token["expires_in"]
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid refresh token"
        )


@router.post("/logout")
async def logout(refresh_token: str):
    """Logout and invalidate tokens."""
    try:
        keycloak_openid.logout(refresh_token)
        return {"message": "Successfully logged out"}
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

"""
API endpoints for SSO integration.

Provides health check and webhook endpoints.
"""
from fastapi import APIRouter, HTTPException, Depends, Request
from typing import Any

from .factory import get_sso_client
from .config import settings


router = APIRouter(
    prefix="/api/integrations/sso",
    tags=["SSO Integration"],
)


@router.get("/health")
async def health_check() -> dict[str, Any]:
    """
    Health check for SSO integration.
    
    Returns configuration status and mock/production mode.
    """
    client = get_sso_client()
    
    return {
        "integration": "SSO",
        "status": "healthy",
        "mode": "mock" if client.is_mock else "production",
        "configured": settings.is_configured,
        "warnings": [
            "Using mock client. Set SSO_USE_MOCK=false for production."
        ] if client.is_mock else [],
    }


@router.post("/webhook")
async def webhook(request: Request) -> dict[str, str]:
    """
    Webhook endpoint for SSO callbacks.
    
    TODO: Implement webhook signature verification and processing.
    """
    # TODO: Verify webhook signature
    # TODO: Process webhook payload
    # TODO: Update relevant records
    
    body = await request.json()
    print(f"[SSO WEBHOOK] Received: {body}")
    
    return {"status": "received"}

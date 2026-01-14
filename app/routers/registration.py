# ============================================================================
# File: app/routers/registration.py
# ============================================================================
from fastapi import APIRouter, HTTPException, Depends
from datetime import datetime, timedelta
from typing import Optional

from app.models import (
    ClientRegistrationRequest,
    ClientRegistrationResponse,
    ErrorResponse,
)
from app.services import AzureService, TokenService
from app.repositories.client_repository import client_repository
from app.dependencies import verify_registration_token
from app.config import settings

router = APIRouter(prefix="", tags=["registration"])

azure_service = AzureService()
token_service = TokenService()


@router.post(
    "/register",
    response_model=ClientRegistrationResponse,
    responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}},
    summary="Register a new OAuth client",
)
async def register_client(registration: ClientRegistrationRequest):
    """Register a new OAuth 2.0 client dynamically"""
    try:
        # Get Azure access token
        access_token = await azure_service.get_access_token()

        # Register app in Azure
        azure_app = await azure_service.register_application(registration, access_token)

        # Generate registration access token
        reg_token = token_service.generate_registration_token()

        # Store client info
        client_repository.save(
            client_id=azure_app.client_id,
            registration=registration,
            azure_app_id=azure_app.app_id,
            registration_token=reg_token,
        )

        # Build response
        return _build_registration_response(registration, azure_app, reg_token)

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@router.get(
    "/register/{client_id}",
    response_model=ClientRegistrationResponse,
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
    summary="Read client configuration",
)
async def read_client(
    client_id: str, token: Optional[str] = Depends(verify_registration_token)
):
    """Read client configuration using the registration access token"""
    if not token:
        raise HTTPException(status_code=401, detail="Missing registration access token")

    client_data = client_repository.get(client_id)
    if not client_data:
        raise HTTPException(status_code=404, detail="Client not found")

    # Verify token
    if token != client_data["registration_token"]:
        raise HTTPException(status_code=401, detail="Invalid registration access token")

    registration = ClientRegistrationRequest(**client_data["registration"])
    created_at = datetime.fromisoformat(client_data["created_at"])

    return ClientRegistrationResponse(
        client_id=client_id,
        client_id_issued_at=int(created_at.timestamp()),
        redirect_uris=[str(uri) for uri in registration.redirect_uris],
        token_endpoint_auth_method=registration.token_endpoint_auth_method,
        grant_types=[gt.value for gt in registration.grant_types],
        response_types=[rt.value for rt in registration.response_types],
        client_name=registration.client_name,
        client_uri=str(registration.client_uri) if registration.client_uri else None,
        logo_uri=str(registration.logo_uri) if registration.logo_uri else None,
        scope=registration.scope,
        contacts=registration.contacts,
        tos_uri=str(registration.tos_uri) if registration.tos_uri else None,
        policy_uri=str(registration.policy_uri) if registration.policy_uri else None,
        registration_access_token=client_data["registration_token"],
        registration_client_uri=f"{settings.base_url}/register/{client_id}",
    )


@router.delete(
    "/register/{client_id}",
    status_code=204,
    responses={401: {"model": ErrorResponse}, 404: {"model": ErrorResponse}},
    summary="Delete client registration",
)
async def delete_client(
    client_id: str, token: Optional[str] = Depends(verify_registration_token)
):
    """Delete a registered client from Azure Entra ID"""
    if not token:
        raise HTTPException(status_code=401, detail="Missing registration access token")

    client_data = client_repository.get(client_id)
    if not client_data:
        raise HTTPException(status_code=404, detail="Client not found")

    # Verify token
    if token != client_data["registration_token"]:
        raise HTTPException(status_code=401, detail="Invalid registration access token")

    try:
        # Get Azure access token
        access_token = await azure_service.get_access_token()

        # Delete from Azure
        await azure_service.delete_application(
            client_data["azure_app_id"], access_token
        )

        # Remove from local storage
        client_repository.delete(client_id)

        return None

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


def _build_registration_response(registration, azure_app, reg_token):
    """Build ClientRegistrationResponse from registration data"""
    now = datetime.utcnow()
    expires = now + timedelta(days=365)

    return ClientRegistrationResponse(
        client_id=azure_app.client_id,
        client_secret=azure_app.client_secret,
        client_id_issued_at=int(now.timestamp()),
        client_secret_expires_at=int(expires.timestamp()),
        redirect_uris=[str(uri) for uri in registration.redirect_uris],
        token_endpoint_auth_method=registration.token_endpoint_auth_method,
        grant_types=[gt.value for gt in registration.grant_types],
        response_types=[rt.value for rt in registration.response_types],
        client_name=registration.client_name,
        client_uri=str(registration.client_uri) if registration.client_uri else None,
        logo_uri=str(registration.logo_uri) if registration.logo_uri else None,
        scope=registration.scope,
        contacts=registration.contacts,
        tos_uri=str(registration.tos_uri) if registration.tos_uri else None,
        policy_uri=str(registration.policy_uri) if registration.policy_uri else None,
        registration_access_token=reg_token,
        registration_client_uri=f"{settings.base_url}/register/{azure_app.client_id}",
    )

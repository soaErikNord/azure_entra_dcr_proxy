# ============================================================================
# File: app/services/azure_service.py
# ============================================================================
import httpx
from datetime import datetime, timedelta
from fastapi import HTTPException
from app.config import settings
from app.models import ClientRegistrationRequest, AzureAppInfo


class AzureService:
    """Service for interacting with Azure Entra ID via Microsoft Graph API"""

    def __init__(self):
        self.tenant_id = settings.azure_tenant_id
        self.client_id = settings.azure_client_id
        self.client_secret = settings.azure_client_secret
        self.graph_endpoint = settings.graph_api_endpoint

    async def get_access_token(self) -> str:
        """Get access token for Microsoft Graph API"""
        async with httpx.AsyncClient() as client:
            token_url = (
                f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
            )
            data = {
                "client_id": self.client_id,
                "client_secret": self.client_secret,
                "scope": "https://graph.microsoft.com/.default",
                "grant_type": "client_credentials",
            }

            try:
                response = await client.post(token_url, data=data)
                response.raise_for_status()
                return (await response.json())["access_token"]
            except httpx.HTTPStatusError as e:
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to get Azure access token: {str(e)}",
                )

    async def register_application(
        self, registration_data: ClientRegistrationRequest, access_token: str
    ) -> AzureAppInfo:
        """Register application in Azure Entra ID"""
        async with httpx.AsyncClient() as client:
            headers = {
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
            }

            # Create application
            app_data = self._build_app_data(registration_data)

            try:
                response = await client.post(
                    f"{self.graph_endpoint}/applications",
                    headers=headers,
                    json=app_data,
                )
                response.raise_for_status()
                app_response = await response.json()

                app_id = app_response["id"]
                client_id = app_response["appId"]

                # Add password credential
                client_secret = await self._add_password_credential(
                    app_id, access_token, headers
                )

                return AzureAppInfo(
                    app_id=app_id, client_id=client_id, client_secret=client_secret
                )

            except httpx.HTTPStatusError as e:
                raise HTTPException(
                    status_code=500,
                    detail=f"Failed to register app in Azure: {e.response.text}",
                )

    def _build_app_data(self, registration_data: ClientRegistrationRequest) -> dict:
        """Build application data for Azure API"""
        app_data = {
            "displayName": registration_data.client_name
            or "Dynamically Registered Client",
            "signInAudience": "AzureADMyOrg",
            "web": {
                "redirectUris": [str(uri) for uri in registration_data.redirect_uris],
                "implicitGrantSettings": {
                    "enableIdTokenIssuance": "id_token"
                    in registration_data.response_types,
                    "enableAccessTokenIssuance": "token"
                    in registration_data.response_types,
                },
            },
            "requiredResourceAccess": [
                {
                    "resourceAppId": "00000003-0000-0000-c000-000000000000",
                    "resourceAccess": [
                        {"id": "e1fe6dd8-ba31-4d61-89e7-88639da4683d", "type": "Scope"}
                    ],
                }
            ],
        }

        if registration_data.logo_uri:
            app_data["info"] = {"logoUrl": str(registration_data.logo_uri)}

        return app_data

    async def _add_password_credential(
        self, app_id: str, access_token: str, headers: dict
    ) -> str:
        """Add password credential to application"""
        async with httpx.AsyncClient() as client:
            secret_data = {
                "passwordCredential": {
                    "displayName": "Auto-generated secret",
                    "endDateTime": (datetime.utcnow() + timedelta(days=365)).isoformat()
                    + "Z",
                }
            }

            try:
                response = await client.post(
                    f"{self.graph_endpoint}/applications/{app_id}/addPassword",
                    headers=headers,
                    json=secret_data,
                )
                response.raise_for_status()
                return (await response.json())["secretText"]

            except httpx.HTTPStatusError:
                raise HTTPException(
                    status_code=500, detail="Failed to create client secret"
                )

    async def delete_application(self, app_id: str, access_token: str) -> None:
        """Delete application from Azure Entra ID"""
        async with httpx.AsyncClient() as client:
            headers = {"Authorization": f"Bearer {access_token}"}

            try:
                response = await client.delete(
                    f"{self.graph_endpoint}/applications/{app_id}", headers=headers
                )

                if response.status_code not in [204, 404]:
                    raise HTTPException(
                        status_code=500, detail="Failed to delete app from Azure"
                    )

            except httpx.HTTPStatusError:
                raise HTTPException(
                    status_code=500, detail="Failed to delete app from Azure"
                )

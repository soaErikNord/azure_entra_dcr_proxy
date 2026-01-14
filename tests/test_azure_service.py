# ============================================================================
# File: tests/test_azure_service.py
# ============================================================================
import pytest
from unittest.mock import AsyncMock, patch
from app.services.azure_service import AzureService
from app.models import ClientRegistrationRequest
from fastapi import HTTPException


@pytest.mark.asyncio
async def test_get_access_token_failure():
    """Test access token retrieval failure"""
    service = AzureService()

    with patch("httpx.AsyncClient") as mock_client:
        mock_response = AsyncMock()
        mock_response.raise_for_status.side_effect = Exception("Auth failed")

        mock_client.return_value.__aenter__.return_value.post = AsyncMock(
            return_value=mock_response
        )

        with pytest.raises(HTTPException) as exc_info:
            await service.get_access_token()

        assert exc_info.value.status_code == 500


@pytest.mark.asyncio
async def test_register_application_success():
    """Test successful application registration"""
    service = AzureService()

    registration = ClientRegistrationRequest(
        redirect_uris=["https://example.com/callback"], client_name="Test App"
    )

    with patch("httpx.AsyncClient") as mock_client:
        # Mock app creation response
        mock_app_response = AsyncMock()
        mock_app_response.json.return_value = {"id": "app123", "appId": "client123"}
        mock_app_response.raise_for_status = AsyncMock()

        # Mock password creation response
        mock_secret_response = AsyncMock()
        mock_secret_response.json.return_value = {"secretText": "secret123"}
        mock_secret_response.raise_for_status = AsyncMock()

        mock_post = AsyncMock(side_effect=[mock_app_response, mock_secret_response])
        mock_client.return_value.__aenter__.return_value.post = mock_post

        result = await service.register_application(registration, "token")

        assert result.app_id == "app123"
        assert result.client_id == "client123"
        assert result.client_secret == "secret123"


@pytest.mark.asyncio
async def test_delete_application_success():
    """Test successful application deletion"""
    service = AzureService()

    with patch("httpx.AsyncClient") as mock_client:
        mock_response = AsyncMock()
        mock_response.status_code = 204

        mock_client.return_value.__aenter__.return_value.delete = AsyncMock(
            return_value=mock_response
        )

        # Should not raise exception
        await service.delete_application("app123", "token")

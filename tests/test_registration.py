# ============================================================================
# File: tests/test_registration.py
# ============================================================================
import pytest
from unittest.mock import patch, AsyncMock
from app.models import AzureAppInfo


@pytest.mark.asyncio
async def test_register_client_success(client, sample_registration_request):
    """Test successful client registration"""
    with patch("app.routers.registration.azure_service") as mock_service:
        mock_service.get_access_token = AsyncMock(return_value="token")
        mock_service.register_application = AsyncMock(
            return_value=AzureAppInfo(
                app_id="app123", client_id="client123", client_secret="secret123"
            )
        )

        response = client.post("/register", json=sample_registration_request)

        assert response.status_code == 200
        data = response.json()
        assert data["client_id"] == "client123"
        assert data["client_secret"] == "secret123"
        assert "registration_access_token" in data
        assert data["client_name"] == "Test Client"


def test_register_client_validation_error(client):
    """Test registration with invalid data"""
    invalid_request = {
        "redirect_uris": [],  # Empty list should fail validation
        "client_name": "Test Client",
    }

    response = client.post("/register", json=invalid_request)
    assert response.status_code == 422


@pytest.mark.asyncio
async def test_read_client_success(client, sample_registration_request):
    """Test reading client configuration"""
    # First register a client
    with patch("app.routers.registration.azure_service") as mock_service:
        mock_service.get_access_token = AsyncMock(return_value="token")
        mock_service.register_application = AsyncMock(
            return_value=AzureAppInfo(
                app_id="app123", client_id="client123", client_secret="secret123"
            )
        )

        register_response = client.post("/register", json=sample_registration_request)
        assert register_response.status_code == 200

        reg_data = register_response.json()
        client_id = reg_data["client_id"]
        reg_token = reg_data["registration_access_token"]

        # Now read the client
        headers = {"Authorization": f"Bearer {reg_token}"}
        read_response = client.get(f"/register/{client_id}", headers=headers)

        assert read_response.status_code == 200
        read_data = read_response.json()
        assert read_data["client_id"] == client_id
        assert read_data["client_name"] == "Test Client"


def test_read_client_not_found(client):
    """Test reading non-existent client"""
    headers = {"Authorization": "Bearer fake_token"}
    response = client.get("/register/nonexistent", headers=headers)
    assert response.status_code == 404


def test_read_client_invalid_token(client, sample_registration_request):
    """Test reading client with invalid token"""
    with patch("app.routers.registration.azure_service") as mock_service:
        mock_service.get_access_token = AsyncMock(return_value="token")
        mock_service.register_application = AsyncMock(
            return_value=AzureAppInfo(
                app_id="app123", client_id="client123", client_secret="secret123"
            )
        )

        register_response = client.post("/register", json=sample_registration_request)
        client_id = register_response.json()["client_id"]

        # Try with wrong token
        headers = {"Authorization": "Bearer wrong_token"}
        response = client.get(f"/register/{client_id}", headers=headers)
        assert response.status_code == 401


@pytest.mark.asyncio
async def test_delete_client_success(client, sample_registration_request):
    """Test successful client deletion"""
    with patch("app.routers.registration.azure_service") as mock_service:
        mock_service.get_access_token = AsyncMock(return_value="token")
        mock_service.register_application = AsyncMock(
            return_value=AzureAppInfo(
                app_id="app123", client_id="client123", client_secret="secret123"
            )
        )
        mock_service.delete_application = AsyncMock()

        # Register client
        register_response = client.post("/register", json=sample_registration_request)
        reg_data = register_response.json()
        client_id = reg_data["client_id"]
        reg_token = reg_data["registration_access_token"]

        # Delete client
        headers = {"Authorization": f"Bearer {reg_token}"}
        delete_response = client.delete(f"/register/{client_id}", headers=headers)

        assert delete_response.status_code == 204

        # Verify client is deleted
        read_response = client.get(f"/register/{client_id}", headers=headers)
        assert read_response.status_code == 404


def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"

# ============================================================================
# File: tests/conftest.py
# ============================================================================
import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, MagicMock
from app.main import app
from app.services.azure_service import AzureService
from app.repositories.client_repository import ClientRepository


@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


@pytest.fixture
def mock_azure_service(monkeypatch):
    """Mock Azure service"""
    mock = AsyncMock(spec=AzureService)
    mock.get_access_token.return_value = "mock_access_token"
    mock.register_application.return_value = MagicMock(
        app_id="mock_app_id",
        client_id="mock_client_id",
        client_secret="mock_client_secret",
    )
    return mock


@pytest.fixture
def mock_client_repository():
    """Mock client repository"""
    return ClientRepository()


@pytest.fixture
def sample_registration_request():
    """Sample registration request data"""
    return {
        "redirect_uris": ["https://example.com/callback"],
        "client_name": "Test Client",
        "grant_types": ["authorization_code"],
        "response_types": ["code"],
    }

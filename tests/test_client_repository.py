# ============================================================================
# File: tests/test_client_repository.py
# ============================================================================
import pytest
from app.repositories.client_repository import ClientRepository
from app.models import ClientRegistrationRequest


def test_save_and_get_client():
    """Test saving and retrieving client data"""
    repo = ClientRepository()

    registration = ClientRegistrationRequest(
        redirect_uris=["https://example.com/callback"], client_name="Test Client"
    )

    repo.save(
        client_id="client123",
        registration=registration,
        azure_app_id="app123",
        registration_token="token123",
    )

    data = repo.get("client123")
    assert data is not None
    assert data["azure_app_id"] == "app123"
    assert data["registration_token"] == "token123"
    assert data["registration"]["client_name"] == "Test Client"


def test_get_nonexistent_client():
    """Test retrieving non-existent client"""
    repo = ClientRepository()
    data = repo.get("nonexistent")
    assert data is None


def test_delete_client():
    """Test deleting client data"""
    repo = ClientRepository()

    registration = ClientRegistrationRequest(
        redirect_uris=["https://example.com/callback"]
    )

    repo.save("client123", registration, "app123", "token123")
    assert repo.exists("client123")

    result = repo.delete("client123")
    assert result is True
    assert not repo.exists("client123")


def test_delete_nonexistent_client():
    """Test deleting non-existent client"""
    repo = ClientRepository()
    result = repo.delete("nonexistent")
    assert result is False


def test_exists():
    """Test checking client existence"""
    repo = ClientRepository()

    registration = ClientRegistrationRequest(
        redirect_uris=["https://example.com/callback"]
    )

    assert not repo.exists("client123")

    repo.save("client123", registration, "app123", "token123")
    assert repo.exists("client123")

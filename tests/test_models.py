# ============================================================================
# File: tests/test_models.py
# ============================================================================
import pytest
from pydantic import ValidationError
from app.models import (
    ClientRegistrationRequest,
    ClientRegistrationResponse,
    GrantType,
    ResponseType,
)


def test_client_registration_request_valid():
    """Test valid client registration request"""
    request = ClientRegistrationRequest(
        redirect_uris=["https://example.com/callback"],
        client_name="Test Client",
        grant_types=[GrantType.authorization_code],
        response_types=[ResponseType.code],
    )

    assert request.client_name == "Test Client"
    assert len(request.redirect_uris) == 1
    assert request.grant_types[0] == GrantType.authorization_code


def test_client_registration_request_defaults():
    """Test default values in registration request"""
    request = ClientRegistrationRequest(redirect_uris=["https://example.com/callback"])

    assert request.token_endpoint_auth_method == "client_secret_basic"
    assert request.grant_types == ["authorization_code"]
    assert request.response_types == ["code"]
    assert request.scope == "openid profile email"


def test_client_registration_request_invalid_uri():
    """Test validation of invalid redirect URI"""
    with pytest.raises(ValidationError):
        ClientRegistrationRequest(redirect_uris=["not-a-valid-url"])


def test_client_registration_response():
    """Test client registration response model"""
    response = ClientRegistrationResponse(
        client_id="client123",
        client_secret="secret123",
        client_id_issued_at=1234567890,
        client_secret_expires_at=1234567890,
        redirect_uris=["https://example.com/callback"],
        token_endpoint_auth_method="client_secret_basic",
        grant_types=["authorization_code"],
        response_types=["code"],
        registration_access_token="token123",
        registration_client_uri="https://example.com/register/client123",
    )

    assert response.client_id == "client123"
    assert response.client_secret == "secret123"
    assert response.registration_access_token == "token123"


def test_grant_type_enum():
    """Test grant type enum values"""
    assert GrantType.authorization_code.value == "authorization_code"
    assert GrantType.implicit.value == "implicit"
    assert GrantType.client_credentials.value == "client_credentials"
    assert GrantType.refresh_token.value == "refresh_token"


def test_response_type_enum():
    """Test response type enum values"""
    assert ResponseType.code.value == "code"
    assert ResponseType.token.value == "token"
    assert ResponseType.id_token.value == "id_token"

# ============================================================================
# File: tests/test_token_service.py
# ============================================================================
import pytest
from app.services.token_service import TokenService


def test_generate_registration_token():
    """Test token generation"""
    token1 = TokenService.generate_registration_token()
    token2 = TokenService.generate_registration_token()

    # Tokens should be non-empty strings
    assert isinstance(token1, str)
    assert len(token1) > 0

    # Tokens should be unique
    assert token1 != token2

    # Tokens should be URL-safe
    assert all(c.isalnum() or c in "-_" for c in token1)

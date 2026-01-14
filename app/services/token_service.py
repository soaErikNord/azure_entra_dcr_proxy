# ============================================================================
# File: app/services/token_service.py
# ============================================================================
import secrets


class TokenService:
    """Service for generating secure tokens"""

    @staticmethod
    def generate_registration_token() -> str:
        """Generate a secure registration access token"""
        return secrets.token_urlsafe(32)

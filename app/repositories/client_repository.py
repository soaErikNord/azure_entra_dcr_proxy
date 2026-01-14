# ============================================================================
# File: app/repositories/client_repository.py
# ============================================================================
from typing import Optional, Dict
from datetime import datetime
from app.models import ClientRegistrationRequest


class ClientRepository:
    """Repository for storing and retrieving client registrations"""

    def __init__(self):
        self._storage: Dict[str, dict] = {}

    def save(
        self,
        client_id: str,
        registration: ClientRegistrationRequest,
        azure_app_id: str,
        registration_token: str,
    ) -> None:
        """Save client registration data"""
        self._storage[client_id] = {
            "registration": registration.model_dump(),
            "azure_app_id": azure_app_id,
            "registration_token": registration_token,
            "created_at": datetime.utcnow().isoformat(),
        }

    def get(self, client_id: str) -> Optional[dict]:
        """Retrieve client registration data"""
        return self._storage.get(client_id)

    def delete(self, client_id: str) -> bool:
        """Delete client registration data"""
        if client_id in self._storage:
            del self._storage[client_id]
            return True
        return False

    def exists(self, client_id: str) -> bool:
        """Check if client exists"""
        return client_id in self._storage


# Global repository instance
client_repository = ClientRepository()

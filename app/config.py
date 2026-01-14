# ============================================================================
# File: app/config.py
# ============================================================================
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    azure_tenant_id: Optional[str] = None
    azure_client_id: Optional[str] = None
    azure_client_secret: Optional[str] = None
    graph_api_endpoint: str = "https://graph.microsoft.com/v1.0"
    base_url: str = "http://localhost:8000"

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()

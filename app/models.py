# ============================================================================
# File: app/models.py
# ============================================================================
from pydantic import BaseModel, Field, HttpUrl
from typing import Optional, List
from enum import Enum


class GrantType(str, Enum):
    authorization_code = "authorization_code"
    implicit = "implicit"
    client_credentials = "client_credentials"
    refresh_token = "refresh_token"


class ResponseType(str, Enum):
    code = "code"
    token = "token"
    id_token = "id_token"


class ClientRegistrationRequest(BaseModel):
    redirect_uris: List[HttpUrl] = Field(..., description="Array of redirection URIs")
    token_endpoint_auth_method: Optional[str] = Field(
        "client_secret_basic", description="Authentication method"
    )
    grant_types: Optional[List[GrantType]] = Field(
        ["authorization_code"], description="OAuth 2.0 grant types"
    )
    response_types: Optional[List[ResponseType]] = Field(
        ["code"], description="OAuth 2.0 response types"
    )
    client_name: Optional[str] = Field(None, description="Human-readable client name")
    client_uri: Optional[HttpUrl] = Field(None, description="URL of client home page")
    logo_uri: Optional[HttpUrl] = Field(None, description="URL of client logo")
    scope: Optional[str] = Field(
        "openid profile email", description="Space-separated scope values"
    )
    contacts: Optional[List[str]] = Field(None, description="Contact email addresses")
    tos_uri: Optional[HttpUrl] = Field(None, description="Terms of service URL")
    policy_uri: Optional[HttpUrl] = Field(None, description="Privacy policy URL")
    jwks_uri: Optional[HttpUrl] = Field(None, description="URL for JSON Web Key Set")
    software_id: Optional[str] = Field(None, description="Software identifier")
    software_version: Optional[str] = Field(None, description="Software version")


class ClientRegistrationResponse(BaseModel):
    client_id: str
    client_secret: Optional[str] = None
    client_id_issued_at: int
    client_secret_expires_at: int = 0
    redirect_uris: List[str]
    token_endpoint_auth_method: str
    grant_types: List[str]
    response_types: List[str]
    client_name: Optional[str] = None
    client_uri: Optional[str] = None
    logo_uri: Optional[str] = None
    scope: Optional[str] = None
    contacts: Optional[List[str]] = None
    tos_uri: Optional[str] = None
    policy_uri: Optional[str] = None
    registration_access_token: str
    registration_client_uri: str


class ErrorResponse(BaseModel):
    error: str
    error_description: Optional[str] = None


class AzureAppInfo(BaseModel):
    app_id: str
    client_id: str
    client_secret: str


class StoredClientData(BaseModel):
    registration: dict
    azure_app_id: str
    registration_token: str
    created_at: str

# ============================================================================
# File: app/dependencies.py
# ============================================================================
from fastapi import Header, HTTPException
from typing import Optional


async def verify_registration_token(
    authorization: Optional[str] = Header(None),
) -> Optional[str]:
    """Extract and return the bearer token from Authorization header"""
    if not authorization:
        return None

    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401, detail="Invalid authorization header format"
        )

    return authorization.replace("Bearer ", "")

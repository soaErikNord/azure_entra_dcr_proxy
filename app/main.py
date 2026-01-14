# ============================================================================
# File: app/main.py
# ============================================================================
from fastapi import FastAPI
from app.routers import registration

app = FastAPI(
    title="Azure Entra ID Dynamic Client Registration API",
    description="RFC 7591 compliant Dynamic Client Registration for Azure Entra ID",
    version="1.0.0",
)

app.include_router(registration.router)


@app.get("/health", tags=["health"])
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "Azure Entra ID Dynamic Client Registration",
    }

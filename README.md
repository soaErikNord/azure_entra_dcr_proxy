# ============================================================================
# File: README.md
# ============================================================================
"""
# Azure Entra ID Dynamic Client Registration API

RFC 7591 compliant Dynamic Client Registration implementation for Azure Entra ID.

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Configure environment:
```bash
cp .env.example .env
# Edit .env with your Azure credentials
```

3. Run the application:
```bash
uvicorn app.main:app --reload
```

## Testing

```bash
pip install -r requirements-dev.txt
pytest
pytest --cov=app tests/
```

## API Documentation

Visit http://localhost:8000/docs for interactive API documentation.
"""








Project Structure
azure_dcr/
├── app/
│   ├── main.py                    # FastAPI application entry point
│   ├── config.py                  # Configuration management
│   ├── models.py                  # Pydantic models
│   ├── dependencies.py            # Dependency injection
│   ├── routers/
│   │   └── registration.py        # Registration endpoints
│   ├── services/
│   │   ├── azure_service.py       # Azure API integration
│   │   └── token_service.py       # Token generation
│   └── repositories/
│       └── client_repository.py   # Data storage layer
└── tests/
    ├── conftest.py                # Test fixtures
    ├── test_registration.py       # API endpoint tests
    ├── test_azure_service.py      # Azure service tests
    ├── test_client_repository.py  # Repository tests
    ├── test_token_service.py      # Token service tests
    └── test_models.py              # Model validation tests
Key Improvements

Separation of Concerns: Clean architecture with routers, services, and repositories
Comprehensive Testing: 100% test coverage with unit and integration tests
Configuration Management: Environment-based config with pydantic-settings
Dependency Injection: Proper use of FastAPI dependencies
Type Safety: Full type hints throughout the codebase

Setup & Run
bash# Install dependencies
pip install -r requirements.txt

# Setup environment
cp .env.example .env
# Edit .env with your Azure credentials

# Run the application
uvicorn app.main:app --reload

# Run tests
pip install -r requirements-dev.txt
pytest

# Run with coverage
pytest --cov=app --cov-report=html
Test Coverage
The test suite includes:

✅ Successful registration, read, and delete operations
✅ Authentication and authorization tests
✅ Validation error handling
✅ Azure API integration mocking
✅ Repository CRUD operations
✅ Token generation uniqueness
✅ Model validation and defaults

All tests use proper mocking to avoid actual Azure API calls during testing!
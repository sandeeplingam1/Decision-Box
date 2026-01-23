"""Unit tests for decision endpoints."""
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import Base, engine, SessionLocal
from backend.models import Tenant, ApiKey

client = TestClient(app)


@pytest.fixture(scope="function")
def test_db():
    """Create test database."""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    
    # Create test tenant and API key
    tenant = Tenant(
        id="test-tenant",
        name="Test Company",
        is_active=True
    )
    db.add(tenant)
    
    api_key = ApiKey(
        key="test_api_key_123",
        tenant_id="test-tenant",
        name="Test API Key",
        is_active=True
    )
    db.add(api_key)
    
    db.commit()
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)


def test_health_check():
    """Test health check endpoint."""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_decision_without_api_key():
    """Test decision creation without API key."""
    response = client.post("/v1/decisions", json={
        "tenant_id": "test-tenant",
        "decision_type": "test",
        "actor": "test",
        "context": {},
        "options": [{"id": "opt1", "label": "Option 1"}]
    })
    assert response.status_code == 403  # Forbidden without API key


def test_create_decision_with_invalid_api_key():
    """Test decision creation with invalid API key."""
    response = client.post(
        "/v1/decisions",
        json={
            "tenant_id": "test-tenant",
            "decision_type": "test",
            "actor": "test",
            "context": {},
            "options": [{"id": "opt1", "label": "Option 1"}]
        },
        headers={"X-API-Key": "invalid_key"}
    )
    assert response.status_code == 401  # Unauthorized


@pytest.mark.asyncio
async def test_create_decision_success(test_db):
    """Test successful decision creation."""
    response = client.post(
        "/v1/decisions",
        json={
            "tenant_id": "test-tenant",
            "decision_type": "alert_triage",
            "actor": "test-user",
            "context": {
                "severity": "high",
                "service": "api"
            },
            "options": [
                {"id": "escalate", "label": "Escalate"},
                {"id": "ignore", "label": "Ignore"}
            ]
        },
        headers={"X-API-Key": "test_api_key_123"}
    )
    
    assert response.status_code == 200
    data = response.json()
    
    assert "decision_id" in data
    assert "recommended_option_id" in data
    assert "confidence" in data
    assert "explanation" in data
    assert data["recommended_option_id"] in ["escalate", "ignore"]
    assert 0.0 <= data["confidence"] <= 1.0


def test_get_decision_not_found():
    """Test retrieving non-existent decision."""
    response = client.get(
        "/v1/decisions/nonexistent",
        headers={"X-API-Key": "test_api_key_123"}
    )
    assert response.status_code == 404

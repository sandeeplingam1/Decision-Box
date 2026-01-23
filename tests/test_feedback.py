"""Unit tests for feedback endpoints."""
import pytest
from fastapi.testclient import TestClient
from backend.main import app
from backend.database import Base, engine, SessionLocal
from backend.models import Tenant, ApiKey, Decision

client = TestClient(app)


@pytest.fixture(scope="function")
def test_db_with_decision():
    """Create test database with a decision."""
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
    
    # Create a test decision
    decision = Decision(
        id="test_decision_123",
        tenant_id="test-tenant",
        decision_type="test",
        actor="test",
        context={"test": "data"},
        options=[{"id": "opt1", "label": "Option 1"}],
        recommended_option_id="opt1",
        confidence=0.8,
        explanation="Test explanation"
    )
    db.add(decision)
    
    db.commit()
    
    yield db
    
    db.close()
    Base.metadata.drop_all(bind=engine)


def test_submit_feedback_success(test_db_with_decision):
    """Test successful feedback submission."""
    response = client.post(
        "/v1/feedback",
        json={
            "decision_id": "test_decision_123",
            "outcome": "success",
            "signals": {
                "resolution_time": 15,
                "user_satisfied": True
            }
        },
        headers={"X-API-Key": "test_api_key_123"}
    )
    
    assert response.status_code == 201
    data = response.json()
    
    assert "feedback_id" in data
    assert data["decision_id"] == "test_decision_123"
    assert data["outcome"] == "success"


def test_submit_feedback_decision_not_found():
    """Test feedback submission for non-existent decision."""
    response = client.post(
        "/v1/feedback",
        json={
            "decision_id": "nonexistent",
            "outcome": "success"
        },
        headers={"X-API-Key": "test_api_key_123"}
    )
    
    assert response.status_code == 404

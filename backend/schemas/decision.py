"""Pydantic schemas for decision requests and responses."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class OptionSchema(BaseModel):
    """Schema for a decision option."""
    id: str = Field(..., description="Unique identifier for the option")
    label: str = Field(..., description="Human-readable label")
    attributes: Optional[Dict[str, Any]] = Field(default={}, description="Option-specific attributes")
    cost: Optional[float] = Field(None, description="Estimated cost of this option")
    risk: Optional[float] = Field(None, description="Risk score (0-1)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "escalate",
                "label": "Escalate to on-call engineer",
                "attributes": {"urgency": "high", "team": "backend"},
                "cost": 100.0,
                "risk": 0.2
            }
        }


class DecisionRequest(BaseModel):
    """Schema for decision request."""
    tenant_id: str = Field(..., description="Tenant identifier")
    decision_type: str = Field(..., description="Type of decision (e.g., alert_triage, ticket_prioritization)")
    actor: str = Field(..., description="User or service making the request")
    context: Dict[str, Any] = Field(..., description="Context data for the decision")
    options: List[OptionSchema] = Field(..., min_length=1, description="Available options to choose from")
    constraints: Optional[Dict[str, Any]] = Field(default=None, description="Optional constraints")
    policy_version: Optional[str] = Field(default=None, description="Policy version to apply")
    trace_id: Optional[str] = Field(default=None, description="Tracing identifier for debugging")
    time_budget_ms: Optional[int] = Field(default=None, description="Maximum time allowed for decision")
    
    class Config:
        json_schema_extra = {
            "example": {
                "tenant_id": "acme-corp",
                "decision_type": "alert_triage",
                "actor": "monitoring-system",
                "context": {
                    "alert_severity": "high",
                    "service": "api-gateway",
                    "error_rate": 0.15,
                    "timestamp": "2024-01-20T10:30:00Z"
                },
                "options": [
                    {"id": "escalate", "label": "Escalate to on-call"},
                    {"id": "investigate", "label": "Auto-investigate"},
                    {"id": "ignore", "label": "Mark as false positive"}
                ],
                "trace_id": "trace-123-456"
            }
        }


class EvidenceItem(BaseModel):
    """Schema for evidence supporting a decision."""
    source: str = Field(..., description="Source of evidence")
    value: Any = Field(..., description="Evidence value")
    weight: Optional[float] = Field(None, description="Weight/importance of this evidence")
    
    class Config:
        json_schema_extra = {
            "example": {
                "source": "error_rate",
                "value": 0.15,
                "weight": 0.8
            }
        }


class AlternativeOption(BaseModel):
    """Schema for alternative option in decision response."""
    option_id: str
    confidence: float
    reason: Optional[str] = None


class DecisionResponse(BaseModel):
    """Schema for decision response."""
    decision_id: str = Field(..., description="Unique decision identifier")
    recommended_option_id: str = Field(..., description="ID of recommended option")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confidence score (0-1)")
    explanation: str = Field(..., description="Human-readable explanation")
    evidence: List[EvidenceItem] = Field(default=[], description="Evidence supporting the decision")
    alternatives: List[AlternativeOption] = Field(default=[], description="Alternative options ranked by confidence")
    required_approval: bool = Field(default=False, description="Whether human approval is required")
    expires_at: Optional[datetime] = Field(default=None, description="When the decision expires")
    processing_time_ms: Optional[int] = Field(default=None, description="Time taken to process")
    
    class Config:
        json_schema_extra = {
            "example": {
                "decision_id": "dec_abc123",
                "recommended_option_id": "escalate",
                "confidence": 0.87,
                "explanation": "High error rate (15%) on critical service warrants immediate escalation",
                "evidence": [
                    {"source": "error_rate", "value": 0.15, "weight": 0.8},
                    {"source": "service_criticality", "value": "high", "weight": 0.9}
                ],
                "alternatives": [
                    {"option_id": "investigate", "confidence": 0.45, "reason": "Lower priority given severity"}
                ],
                "required_approval": False,
                "processing_time_ms": 234
            }
        }


class DecisionRetrievalResponse(BaseModel):
    """Schema for retrieving a decision record."""
    decision_id: str
    tenant_id: str
    decision_type: str
    actor: str
    context: Dict[str, Any]
    options: List[OptionSchema]
    recommended_option_id: str
    confidence: float
    explanation: str
    evidence: List[EvidenceItem]
    created_at: datetime
    feedback_count: int = 0
    
    class Config:
        from_attributes = True

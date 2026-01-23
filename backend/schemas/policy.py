"""Pydantic schemas for policies."""
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime


class PolicyRequest(BaseModel):
    """Schema for creating/updating a policy."""
    decision_type: str = Field(..., description="Decision type this policy applies to")
    version: str = Field(default="1.0", description="Policy version")
    allowlist_actions: Optional[List[str]] = Field(default=None, description="List of allowed action IDs")
    denylist_actions: Optional[List[str]] = Field(default=None, description="List of forbidden action IDs")
    min_confidence_threshold: Optional[float] = Field(default=0.0, ge=0.0, le=1.0, description="Minimum confidence required")
    require_human_approval: Optional[bool] = Field(default=False, description="Always require human approval")
    approval_confidence_threshold: Optional[float] = Field(default=None, ge=0.0, le=1.0, description="Confidence below which approval is required")
    pii_handling_rules: Optional[Dict[str, Any]] = Field(default=None, description="PII handling configuration")
    
    class Config:
        json_schema_extra = {
            "example": {
                "decision_type": "alert_triage",
                "version": "1.0",
                "allowlist_actions": ["escalate", "investigate", "ignore"],
                "min_confidence_threshold": 0.7,
                "require_human_approval": False,
                "approval_confidence_threshold": 0.5,
                "pii_handling_rules": {
                    "strip_emails": True,
                    "anonymize_ips": True
                }
            }
        }


class PolicyResponse(BaseModel):
    """Schema for policy response."""
    policy_id: int
    tenant_id: str
    decision_type: str
    version: str
    allowlist_actions: Optional[List[str]]
    denylist_actions: Optional[List[str]]
    min_confidence_threshold: float
    require_human_approval: bool
    approval_confidence_threshold: Optional[float]
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "policy_id": 1,
                "tenant_id": "acme-corp",
                "decision_type": "alert_triage",
                "version": "1.0",
                "allowlist_actions": ["escalate", "investigate"],
                "denylist_actions": ["ignore"],
                "min_confidence_threshold": 0.7,
                "require_human_approval": False,
                "approval_confidence_threshold": 0.5,
                "is_active": True,
                "created_at": "2024-01-20T10:00:00Z",
                "updated_at": "2024-01-20T10:00:00Z"
            }
        }

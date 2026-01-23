"""Pydantic schemas for feedback."""
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional
from datetime import datetime


class FeedbackRequest(BaseModel):
    """Schema for feedback submission."""
    decision_id: str = Field(..., description="ID of the decision being evaluated")
    outcome: str = Field(..., description="Outcome of the decision (success, failure, partial, etc.)")
    signals: Optional[Dict[str, Any]] = Field(default={}, description="Additional feedback signals")
    submitted_by: Optional[str] = Field(default=None, description="Who submitted the feedback")
    
    class Config:
        json_schema_extra = {
            "example": {
                "decision_id": "dec_abc123",
                "outcome": "success",
                "signals": {
                    "resolution_time_minutes": 15,
                    "root_cause_found": True,
                    "customer_impact": "none"
                },
                "submitted_by": "engineer@acme.com"
            }
        }


class FeedbackResponse(BaseModel):
    """Schema for feedback response."""
    feedback_id: int
    decision_id: str
    outcome: str
    created_at: datetime
    message: str = "Feedback recorded successfully"
    
    class Config:
        json_schema_extra = {
            "example": {
                "feedback_id": 123,
                "decision_id": "dec_abc123",
                "outcome": "success",
                "created_at": "2024-01-20T10:45:00Z",
                "message": "Feedback recorded successfully"
            }
        }

"""Metrics API endpoints."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
from datetime import datetime, timedelta
from pydantic import BaseModel
from backend.database import get_db
from backend.auth import verify_api_key, AuthContext
from backend.models import Decision, Feedback

router = APIRouter(prefix="/v1/metrics", tags=["metrics"])


class MetricsResponse(BaseModel):
    """Metrics response schema."""
    total_decisions: int
    decision_types: dict
    avg_confidence: float
    avg_processing_time_ms: float
    
    # Feedback metrics
    total_feedback: int
    success_rate: float
    override_rate: float
    
    # Decision adoption
    decisions_with_feedback: int
    adoption_rate: float
    
    # Time to decision
    avg_time_to_decision_ms: float


@router.get("", response_model=MetricsResponse)
async def get_metrics(
    decision_type: Optional[str] = None,
    start_date: Optional[datetime] = Query(default=None),
    end_date: Optional[datetime] = Query(default=None),
    auth: AuthContext = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """
    Get metrics for measuring ROI and system performance.
    
    Provides insights on:
    - Decision volume and types
    - Average confidence and processing time
    - Success rate from feedback
    - Decision adoption rate
    
    Args:
        decision_type: Optional filter by decision type
        start_date: Start of time range
        end_date: End of time range
        auth: Authentication context
        db: Database session
        
    Returns:
        Aggregated metrics
    """
    # Default to last 30 days if no dates provided
    if not end_date:
        end_date = datetime.utcnow()
    if not start_date:
        start_date = end_date - timedelta(days=30)
    
    # Base query
    query = db.query(Decision).filter(
        Decision.tenant_id == auth.tenant_id,
        Decision.created_at >= start_date,
        Decision.created_at <= end_date
    )
    
    if decision_type:
        query = query.filter(Decision.decision_type == decision_type)
    
    decisions = query.all()
    total_decisions = len(decisions)
    
    if total_decisions == 0:
        return MetricsResponse(
            total_decisions=0,
            decision_types={},
            avg_confidence=0.0,
            avg_processing_time_ms=0.0,
            total_feedback=0,
            success_rate=0.0,
            override_rate=0.0,
            decisions_with_feedback=0,
            adoption_rate=0.0,
            avg_time_to_decision_ms=0.0
        )
    
    # Calculate decision type distribution
    decision_types = {}
    for decision in decisions:
        dt = decision.decision_type
        decision_types[dt] = decision_types.get(dt, 0) + 1
    
    # Calculate average confidence
    avg_confidence = sum(d.confidence for d in decisions) / total_decisions
    
    # Calculate average processing time
    processing_times = [d.processing_time_ms for d in decisions if d.processing_time_ms]
    avg_processing_time = sum(processing_times) / len(processing_times) if processing_times else 0.0
    
    # Feedback metrics
    feedback_query = db.query(Feedback).join(Decision).filter(
        Decision.tenant_id == auth.tenant_id,
        Decision.created_at >= start_date,
        Decision.created_at <= end_date
    )
    
    if decision_type:
        feedback_query = feedback_query.filter(Decision.decision_type == decision_type)
    
    all_feedback = feedback_query.all()
    total_feedback = len(all_feedback)
    
    # Success rate
    success_feedback = [f for f in all_feedback if f.outcome == "success"]
    success_rate = len(success_feedback) / total_feedback if total_feedback > 0 else 0.0
    
    # Override rate (decisions marked as "override" or "failure")
    override_feedback = [f for f in all_feedback if f.outcome in ["override", "failure"]]
    override_rate = len(override_feedback) / total_feedback if total_feedback > 0 else 0.0
    
    # Decision adoption (decisions that received feedback)
    decisions_with_feedback = len(set(f.decision_id for f in all_feedback))
    adoption_rate = decisions_with_feedback / total_decisions if total_decisions > 0 else 0.0
    
    # Average time to decision (same as processing time for now)
    avg_time_to_decision = avg_processing_time
    
    return MetricsResponse(
        total_decisions=total_decisions,
        decision_types=decision_types,
        avg_confidence=round(avg_confidence, 3),
        avg_processing_time_ms=round(avg_processing_time, 2),
        total_feedback=total_feedback,
        success_rate=round(success_rate, 3),
        override_rate=round(override_rate, 3),
        decisions_with_feedback=decisions_with_feedback,
        adoption_rate=round(adoption_rate, 3),
        avg_time_to_decision_ms=round(avg_time_to_decision, 2)
    )

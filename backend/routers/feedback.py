"""Feedback API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.auth import verify_api_key, AuthContext
from backend.schemas.feedback import FeedbackRequest, FeedbackResponse
from backend.models import Feedback, Decision
from datetime import datetime

router = APIRouter(prefix="/v1/feedback", tags=["feedback"])


@router.post("", response_model=FeedbackResponse, status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    request: FeedbackRequest,
    auth: AuthContext = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """
    Submit feedback on a decision outcome.
    
    Feedback is used to improve future recommendations through learning.
    
    Args:
        request: Feedback data
        auth: Authentication context
        db: Database session
        
    Returns:
        Feedback confirmation
        
    Raises:
        HTTPException: If decision not found or feedback invalid
    """
    # Verify decision exists and belongs to tenant
    decision = db.query(Decision).filter(
        Decision.id == request.decision_id,
        Decision.tenant_id == auth.tenant_id
    ).first()
    
    if not decision:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Decision not found or access denied"
        )
    
    # Create feedback record
    feedback = Feedback(
        decision_id=request.decision_id,
        outcome=request.outcome,
        signals=request.signals,
        submitted_by=request.submitted_by or auth.actor
    )
    
    db.add(feedback)
    db.commit()
    db.refresh(feedback)
    
    return FeedbackResponse(
        feedback_id=feedback.id,
        decision_id=feedback.decision_id,
        outcome=feedback.outcome,
        created_at=feedback.created_at,
        message="Feedback recorded successfully"
    )

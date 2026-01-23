"""Decision API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.auth import verify_api_key, AuthContext
from backend.schemas.decision import (
    DecisionRequest,
    DecisionResponse,
    DecisionRetrievalResponse
)
from backend.services.decision_engine import DecisionEngine

router = APIRouter(prefix="/v1/decisions", tags=["decisions"])


@router.post("", response_model=DecisionResponse, status_code=status.HTTP_200_OK)
async def create_decision(
    request: DecisionRequest,
    auth: AuthContext = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """
    Make a decision based on context and options.
    
    This is the core endpoint that analyzes context, evaluates options,
    and returns a recommendation with confidence score and explanation.
    
    Args:
        request: Decision request with context and options
        auth: Authentication context
        db: Database session
        
    Returns:
        Decision response with recommendation
        
    Raises:
        HTTPException: If decision cannot be made
    """
    try:
        engine = DecisionEngine(db)
        response = await engine.make_decision(request, auth.tenant_id)
        return response
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to make decision: {str(e)}"
        )


@router.get("/{decision_id}", response_model=DecisionRetrievalResponse)
async def get_decision(
    decision_id: str,
    auth: AuthContext = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """
    Retrieve a decision record by ID.
    
    Used for auditing, debugging, and reviewing past decisions.
    
    Args:
        decision_id: Unique decision identifier
        auth: Authentication context
        db: Database session
        
    Returns:
        Complete decision record
        
    Raises:
        HTTPException: If decision not found or access denied
    """
    try:
        engine = DecisionEngine(db)
        decision = engine.get_decision(decision_id, auth.tenant_id)
        
        # Count feedback
        feedback_count = len(decision.feedback) if decision.feedback else 0
        
        return DecisionRetrievalResponse(
            decision_id=decision.id,
            tenant_id=decision.tenant_id,
            decision_type=decision.decision_type,
            actor=decision.actor,
            context=decision.context,
            options=decision.options,
            recommended_option_id=decision.recommended_option_id,
            confidence=decision.confidence,
            explanation=decision.explanation,
            evidence=decision.evidence or [],
            created_at=decision.created_at,
            feedback_count=feedback_count
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )

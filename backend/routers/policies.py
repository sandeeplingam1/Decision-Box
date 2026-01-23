"""Policy API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from backend.database import get_db
from backend.auth import verify_api_key, AuthContext
from backend.schemas.policy import PolicyRequest, PolicyResponse
from backend.models import Policy

router = APIRouter(prefix="/v1/policies", tags=["policies"])


@router.get("", response_model=List[PolicyResponse])
async def list_policies(
    decision_type: str = None,
    auth: AuthContext = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """
    List policies for the tenant.
    
    Args:
        decision_type: Optional filter by decision type
        auth: Authentication context
        db: Database session
        
    Returns:
        List of policies
    """
    query = db.query(Policy).filter(
        Policy.tenant_id == auth.tenant_id,
        Policy.is_active == True
    )
    
    if decision_type:
        query = query.filter(Policy.decision_type == decision_type)
    
    policies = query.order_by(Policy.created_at.desc()).all()
    
    return [PolicyResponse.model_validate(p) for p in policies]


@router.post("", response_model=PolicyResponse, status_code=status.HTTP_201_CREATED)
async def create_policy(
    request: PolicyRequest,
    auth: AuthContext = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """
    Create or update a policy.
    
    Policies define governance rules for decision-making.
    
    Args:
        request: Policy configuration
        auth: Authentication context
        db: Database session
        
    Returns:
        Created policy
    """
    # Check if policy already exists for this decision type
    existing = db.query(Policy).filter(
        Policy.tenant_id == auth.tenant_id,
        Policy.decision_type == request.decision_type,
        Policy.version == request.version
    ).first()
    
    if existing:
        # Update existing policy
        existing.allowlist_actions = request.allowlist_actions
        existing.denylist_actions = request.denylist_actions
        existing.min_confidence_threshold = request.min_confidence_threshold
        existing.require_human_approval = request.require_human_approval
        existing.approval_confidence_threshold = request.approval_confidence_threshold
        existing.pii_handling_rules = request.pii_handling_rules
        
        db.commit()
        db.refresh(existing)
        
        return PolicyResponse.model_validate(existing)
    
    # Create new policy
    policy = Policy(
        tenant_id=auth.tenant_id,
        decision_type=request.decision_type,
        version=request.version,
        allowlist_actions=request.allowlist_actions,
        denylist_actions=request.denylist_actions,
        min_confidence_threshold=request.min_confidence_threshold,
        require_human_approval=request.require_human_approval,
        approval_confidence_threshold=request.approval_confidence_threshold,
        pii_handling_rules=request.pii_handling_rules
    )
    
    db.add(policy)
    db.commit()
    db.refresh(policy)
    
    return PolicyResponse.model_validate(policy)

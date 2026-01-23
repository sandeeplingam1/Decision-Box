"""Audit log API endpoints."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel
from backend.database import get_db
from backend.auth import verify_api_key, AuthContext
from backend.models import AuditLog

router = APIRouter(prefix="/v1/audit-logs", tags=["audit"])


class AuditLogResponse(BaseModel):
    """Audit log response schema."""
    id: int
    tenant_id: str
    actor: str
    action: str
    resource_type: Optional[str]
    resource_id: Optional[str]
    timestamp: datetime
    trace_id: Optional[str]
    request_metadata: dict
    response_metadata: dict
    
    class Config:
        from_attributes = True


@router.get("", response_model=List[AuditLogResponse])
async def get_audit_logs(
    actor: Optional[str] = None,
    action: Optional[str] = None,
    resource_type: Optional[str] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    limit: int = Query(default=100, le=1000),
    offset: int = Query(default=0, ge=0),
    auth: AuthContext = Depends(verify_api_key),
    db: Session = Depends(get_db)
):
    """
    Query audit logs for compliance and debugging.
    
    Args:
        actor: Filter by actor
        action: Filter by action
        resource_type: Filter by resource type
        start_date: Filter by start timestamp
        end_date: Filter by end timestamp
        limit: Maximum number of results (default 100, max 1000)
        offset: Offset for pagination
        auth: Authentication context
        db: Database session
        
    Returns:
        List of audit log entries
    """
    query = db.query(AuditLog).filter(
        AuditLog.tenant_id == auth.tenant_id
    )
    
    # Apply filters
    if actor:
        query = query.filter(AuditLog.actor == actor)
    
    if action:
        query = query.filter(AuditLog.action.like(f"%{action}%"))
    
    if resource_type:
        query = query.filter(AuditLog.resource_type == resource_type)
    
    if start_date:
        query = query.filter(AuditLog.timestamp >= start_date)
    
    if end_date:
        query = query.filter(AuditLog.timestamp <= end_date)
    
    # Order by timestamp descending
    query = query.order_by(AuditLog.timestamp.desc())
    
    # Apply pagination
    logs = query.offset(offset).limit(limit).all()
    
    return [AuditLogResponse.model_validate(log) for log in logs]

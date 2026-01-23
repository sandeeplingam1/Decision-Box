"""Authentication and authorization for DecisionBox."""
from fastapi import Depends, HTTPException, status, Security
from fastapi.security import APIKeyHeader
from sqlalchemy.orm import Session
from backend.database import get_db
from backend.models import ApiKey, Tenant
from datetime import datetime

# API Key header scheme
api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)


class AuthContext:
    """Authentication context containing tenant and API key info."""
    def __init__(self, tenant_id: str, api_key: str, actor: str = None):
        self.tenant_id = tenant_id
        self.api_key = api_key
        self.actor = actor or "api"


async def verify_api_key(
    api_key: str = Security(api_key_header),
    db: Session = Depends(get_db)
) -> AuthContext:
    """
    Verify API key and return authentication context.
    
    Args:
        api_key: API key from request header
        db: Database session
        
    Returns:
        AuthContext with tenant information
        
    Raises:
        HTTPException: If API key is invalid or inactive
    """
    # Query API key
    key_record = db.query(ApiKey).filter(
        ApiKey.key == api_key,
        ApiKey.is_active == True
    ).first()
    
    if not key_record:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or inactive API key"
        )
    
    # Check if tenant is active
    tenant = db.query(Tenant).filter(
        Tenant.id == key_record.tenant_id,
        Tenant.is_active == True
    ).first()
    
    if not tenant:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tenant is inactive or not found"
        )
    
    # Update last used timestamp
    key_record.last_used_at = datetime.utcnow()
    db.commit()
    
    return AuthContext(
        tenant_id=tenant.id,
        api_key=api_key
    )


def require_tenant(tenant_id: str, auth: AuthContext) -> None:
    """
    Ensure the authenticated user has access to the specified tenant.
    
    Args:
        tenant_id: Requested tenant ID
        auth: Authentication context
        
    Raises:
        HTTPException: If tenant doesn't match auth context
    """
    if auth.tenant_id != tenant_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Access denied to this tenant"
        )

"""Audit logging middleware for DecisionBox."""
from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
from backend.database import SessionLocal
from backend.models import AuditLog
from backend.config import settings
from datetime import datetime
import json


class AuditLoggingMiddleware(BaseHTTPMiddleware):
    """Middleware to log all API requests for compliance."""
    
    async def dispatch(self, request: Request, call_next):
        """Process request and log audit trail."""
        if not settings.enable_audit_logging:
            return await call_next(request)
        
        # Skip audit logging for health checks
        if request.url.path == "/health":
            return await call_next(request)
        
        # Extract request metadata
        tenant_id = request.headers.get("X-Tenant-ID", "unknown")
        actor = request.headers.get("X-Actor", "unknown")
        trace_id = request.headers.get("X-Trace-ID")
        
        # Process request
        start_time = datetime.utcnow()
        response = await call_next(request)
        duration_ms = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Create audit log entry asynchronously
        try:
            db = SessionLocal()
            audit_log = AuditLog(
                tenant_id=tenant_id,
                actor=actor,
                action=f"{request.method} {request.url.path}",
                resource_type=self._extract_resource_type(request.url.path),
                resource_id=self._extract_resource_id(request.url.path),
                request_metadata={
                    "method": request.method,
                    "path": request.url.path,
                    "query_params": str(request.query_params),
                    "duration_ms": duration_ms
                },
                response_metadata={
                    "status_code": response.status_code
                },
                timestamp=start_time,
                ip_address=request.client.host if request.client else None,
                user_agent=request.headers.get("User-Agent"),
                trace_id=trace_id
            )
            db.add(audit_log)
            db.commit()
        except Exception as e:
            # Don't fail request if audit logging fails
            print(f"Audit logging error: {e}")
        finally:
            db.close()
        
        return response
    
    @staticmethod
    def _extract_resource_type(path: str) -> str:
        """Extract resource type from path."""
        parts = path.strip("/").split("/")
        if len(parts) >= 2:
            return parts[1]  # e.g., /v1/decisions -> decisions
        return "unknown"
    
    @staticmethod
    def _extract_resource_id(path: str) -> str:
        """Extract resource ID from path if present."""
        parts = path.strip("/").split("/")
        if len(parts) >= 3:
            return parts[2]  # e.g., /v1/decisions/dec_123 -> dec_123
        return None

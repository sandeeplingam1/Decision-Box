"""Rate limiting middleware using Redis."""
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
import redis
from backend.config import settings
from datetime import datetime


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Rate limiting middleware using Redis."""
    
    def __init__(self, app):
        super().__init__(app)
        self.redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    
    async def dispatch(self, request: Request, call_next):
        """Check rate limits before processing request."""
        # Skip rate limiting for health checks
        if request.url.path == "/health":
            return await call_next(request)
        
        # Extract tenant from API key or header
        tenant_id = request.headers.get("X-Tenant-ID", "unknown")
        
        # Check rate limits
        await self._check_rate_limit(tenant_id, "minute", settings.rate_limit_per_minute, 60)
        await self._check_rate_limit(tenant_id, "hour", settings.rate_limit_per_hour, 3600)
        
        return await call_next(request)
    
    async def _check_rate_limit(self, tenant_id: str, window: str, limit: int, ttl: int):
        """
        Check if rate limit is exceeded.
        
        Args:
            tenant_id: Tenant identifier
            window: Time window (minute, hour)
            limit: Maximum requests allowed
            ttl: TTL in seconds
            
        Raises:
            HTTPException: If rate limit exceeded
        """
        key = f"rate_limit:{tenant_id}:{window}"
        
        try:
            current = self.redis_client.get(key)
            
            if current is None:
                # First request in this window
                self.redis_client.setex(key, ttl, 1)
            else:
                current_count = int(current)
                if current_count >= limit:
                    raise HTTPException(
                        status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                        detail=f"Rate limit exceeded: {limit} requests per {window}"
                    )
                self.redis_client.incr(key)
        except redis.RedisError as e:
            # Don't block requests if Redis is down
            print(f"Rate limiting error: {e}")

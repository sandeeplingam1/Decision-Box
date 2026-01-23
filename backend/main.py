"""Main FastAPI application for DecisionBox."""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import time

from backend.config import settings
from backend.database import init_db
from backend.middleware.audit_logger import AuditLoggingMiddleware
from backend.middleware.rate_limiter import RateLimitMiddleware

# Import routers
from backend.routers import decisions, feedback, policies, audit, metrics


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan events for startup and shutdown."""
    # Startup
    print("🚀 Starting DecisionBox API...")
    init_db()
    print("✅ Database initialized")
    yield
    # Shutdown
    print("👋 Shutting down DecisionBox API...")


# Create FastAPI app
app = FastAPI(
    title="DecisionBox API",
    description="Industry-standard decision engine with governance, auditability, and measurable ROI",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Add custom middleware
app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuditLoggingMiddleware)


# Health check endpoint
@app.get("/health", tags=["health"])
async def health_check():
    """
    Health check endpoint.
    
    Returns:
        Service status and version
    """
    return {
        "status": "healthy",
        "service": "DecisionBox",
        "version": "1.0.0",
        "timestamp": int(time.time())
    }


# Error handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler."""
    return JSONResponse(
        status_code=500,
        content={
            "detail": "Internal server error",
            "message": str(exc) if settings.log_level == "DEBUG" else "An error occurred"
        }
    )


# Include routers
app.include_router(decisions.router)
app.include_router(feedback.router)
app.include_router(policies.router)
app.include_router(audit.router)
app.include_router(metrics.router)


# Root endpoint
@app.get("/", tags=["root"])
async def root():
    """
    Root endpoint with API information.
    
    Returns:
        Welcome message and links
    """
    return {
        "message": "Welcome to DecisionBox API",
        "description": "Industry-standard decision engine",
        "version": "1.0.0",
        "documentation": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=True
    )

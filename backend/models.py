"""Database models for DecisionBox."""
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import secrets
from backend.database import Base


class Tenant(Base):
    """Multi-tenancy model for customer isolation."""
    __tablename__ = "tenants"
    
    id = Column(String(50), primary_key=True)
    name = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    metadata = Column(JSON, default={})
    
    # Relationships
    api_keys = relationship("ApiKey", back_populates="tenant", cascade="all, delete-orphan")
    decisions = relationship("Decision", back_populates="tenant", cascade="all, delete-orphan")
    policies = relationship("Policy", back_populates="tenant", cascade="all, delete-orphan")
    webhooks = relationship("Webhook", back_populates="tenant", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_tenant_id', 'id'),
    )


class ApiKey(Base):
    """API key model for authentication."""
    __tablename__ = "api_keys"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    key = Column(String(100), unique=True, nullable=False, index=True)
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False)
    name = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)
    last_used_at = Column(DateTime)
    is_active = Column(Boolean, default=True)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="api_keys")
    
    @staticmethod
    def generate_key(prefix: str = "dbx_"):
        """Generate a secure API key."""
        return f"{prefix}{secrets.token_urlsafe(32)}"


class Decision(Base):
    """Core decision record model."""
    __tablename__ = "decisions"
    
    id = Column(String(50), primary_key=True)
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False)
    decision_type = Column(String(100), nullable=False)
    actor = Column(String(255))
    
    # Request data
    context = Column(JSON, nullable=False)
    options = Column(JSON, nullable=False)
    constraints = Column(JSON)
    policy_version = Column(String(50))
    trace_id = Column(String(100))
    time_budget_ms = Column(Integer)
    
    # Response data
    recommended_option_id = Column(String(100), nullable=False)
    confidence = Column(Float, nullable=False)
    explanation = Column(Text)
    evidence = Column(JSON)
    alternatives = Column(JSON)
    required_approval = Column(Boolean, default=False)
    expires_at = Column(DateTime)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    processing_time_ms = Column(Integer)
    model_version = Column(String(50))
    
    # Relationships
    tenant = relationship("Tenant", back_populates="decisions")
    feedback = relationship("Feedback", back_populates="decision", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_decision_tenant_type', 'tenant_id', 'decision_type'),
        Index('idx_decision_created_at', 'created_at'),
        Index('idx_decision_trace_id', 'trace_id'),
    )


class Feedback(Base):
    """Feedback model for learning from outcomes."""
    __tablename__ = "feedback"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    decision_id = Column(String(50), ForeignKey("decisions.id"), nullable=False)
    outcome = Column(String(50), nullable=False)  # success, failure, partial, etc.
    signals = Column(JSON)  # Additional feedback signals
    created_at = Column(DateTime, default=datetime.utcnow)
    submitted_by = Column(String(255))
    
    # Relationships
    decision = relationship("Decision", back_populates="feedback")
    
    __table_args__ = (
        Index('idx_feedback_decision', 'decision_id'),
        Index('idx_feedback_outcome', 'outcome'),
    )


class Policy(Base):
    """Policy model for governance and guardrails."""
    __tablename__ = "policies"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False)
    decision_type = Column(String(100), nullable=False)
    version = Column(String(50), nullable=False)
    
    # Policy rules
    allowlist_actions = Column(JSON)  # List of allowed actions
    denylist_actions = Column(JSON)  # List of forbidden actions
    min_confidence_threshold = Column(Float, default=0.0)
    require_human_approval = Column(Boolean, default=False)
    approval_confidence_threshold = Column(Float)
    pii_handling_rules = Column(JSON)
    
    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Boolean, default=True)
    created_by = Column(String(255))
    
    # Relationships
    tenant = relationship("Tenant", back_populates="policies")
    
    __table_args__ = (
        Index('idx_policy_tenant_type', 'tenant_id', 'decision_type'),
    )


class AuditLog(Base):
    """Audit log model for compliance tracking."""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(50), nullable=False)
    actor = Column(String(255))
    action = Column(String(100), nullable=False)
    resource_type = Column(String(50))
    resource_id = Column(String(100))
    
    # Request/Response metadata (not full payload for PII)
    request_metadata = Column(JSON)
    response_metadata = Column(JSON)
    
    # Tracking
    timestamp = Column(DateTime, default=datetime.utcnow)
    ip_address = Column(String(50))
    user_agent = Column(Text)
    trace_id = Column(String(100))
    
    __table_args__ = (
        Index('idx_audit_tenant_timestamp', 'tenant_id', 'timestamp'),
        Index('idx_audit_actor', 'actor'),
        Index('idx_audit_action', 'action'),
    )


class Webhook(Base):
    """Webhook configuration model for async notifications."""
    __tablename__ = "webhooks"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False)
    url = Column(String(500), nullable=False)
    event_types = Column(JSON, nullable=False)  # List of events to trigger on
    is_active = Column(Boolean, default=True)
    
    # Security
    secret = Column(String(100))  # For signature verification
    
    # Delivery tracking
    created_at = Column(DateTime, default=datetime.utcnow)
    last_triggered_at = Column(DateTime)
    success_count = Column(Integer, default=0)
    failure_count = Column(Integer, default=0)
    
    # Relationships
    tenant = relationship("Tenant", back_populates="webhooks")
    
    __table_args__ = (
        Index('idx_webhook_tenant', 'tenant_id'),
    )


class Connector(Base):
    """Connector configuration model for external integrations."""
    __tablename__ = "connectors"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(50), ForeignKey("tenants.id"), nullable=False)
    connector_type = Column(String(50), nullable=False)  # slack, jira, etc.
    name = Column(String(255))
    
    # Configuration (encrypted credentials)
    config = Column(JSON, nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_sync_at = Column(DateTime)
    
    __table_args__ = (
        Index('idx_connector_tenant_type', 'tenant_id', 'connector_type'),
    )


class Event(Base):
    """Event model for external event ingestion."""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(String(50), nullable=False)
    event_type = Column(String(100), nullable=False)
    event_data = Column(JSON, nullable=False)
    source = Column(String(100))
    
    # Processing
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)
    is_processed = Column(Boolean, default=False)
    
    __table_args__ = (
        Index('idx_event_tenant_type', 'tenant_id', 'event_type'),
        Index('idx_event_processed', 'is_processed'),
    )

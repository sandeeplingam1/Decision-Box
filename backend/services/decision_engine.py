"""Core decision engine service."""
from typing import Dict, List, Any
from sqlalchemy.orm import Session
from datetime import datetime, timedelta
import uuid
from backend.models import Decision
from backend.schemas.decision import (
    DecisionRequest,
    DecisionResponse,
    OptionSchema,
    EvidenceItem,
    AlternativeOption
)
from backend.ai.llm_client import LLMClient
from backend.ai.prompts import get_system_prompt, get_decision_prompt
from backend.ai.confidence_scorer import ConfidenceScorer
from backend.services.policy_enforcer import PolicyEnforcer


class DecisionEngine:
    """Core decision-making engine."""
    
    def __init__(self, db: Session):
        """Initialize decision engine."""
        self.db = db
        self.llm_client = LLMClient()
        self.confidence_scorer = ConfidenceScorer(db)
        self.policy_enforcer = PolicyEnforcer(db)
    
    async def make_decision(
        self,
        request: DecisionRequest,
        tenant_id: str
    ) -> DecisionResponse:
        """
        Make a decision based on request.
        
        Args:
            request: Decision request
            tenant_id: Tenant identifier
            
        Returns:
            Decision response
            
        Raises:
            Exception: If decision cannot be made
        """
        start_time = datetime.utcnow()
        
        # Get active policy
        policy = self.policy_enforcer.get_active_policy(
            tenant_id,
            request.decision_type,
            request.policy_version
        )
        
        # Sanitize context based on PII rules
        sanitized_context = self.policy_enforcer.sanitize_context(
            request.context,
            policy
        )
        
        # Filter options based on policy
        allowed_options = self.policy_enforcer.filter_options(
            request.options,
            policy
        )
        
        if not allowed_options:
            raise Exception("No allowed options after policy filtering")
        
        # Generate decision using AI or fallback
        if self.llm_client.is_available():
            decision_data = await self._make_ai_decision(
                request.decision_type,
                sanitized_context,
                allowed_options
            )
        else:
            decision_data = self.llm_client.generate_fallback_decision(
                [opt.model_dump() for opt in allowed_options],
                sanitized_context
            )
        
        # Validate recommendation against policy
        is_valid, error_msg = self.policy_enforcer.validate_recommendation(
            decision_data["recommended_option_id"],
            decision_data["confidence"],
            policy
        )
        
        if not is_valid:
            raise Exception(f"Policy violation: {error_msg}")
        
        # Calculate calibrated confidence
        calibrated_confidence = self.confidence_scorer.calculate_confidence(
            decision_data["confidence"],
            request.decision_type,
            sanitized_context
        )
        
        # Check if approval required
        requires_approval = self.policy_enforcer.requires_approval(
            calibrated_confidence,
            policy
        )
        
        # Calculate processing time
        processing_time = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        
        # Generate decision ID
        decision_id = f"dec_{uuid.uuid4().hex[:12]}"
        
        # Set expiration (24 hours from now)
        expires_at = datetime.utcnow() + timedelta(hours=24)
        
        # Parse evidence
        evidence = [
            EvidenceItem(**item) for item in decision_data.get("evidence", [])
        ]
        
        # Parse alternatives
        alternatives = [
            AlternativeOption(**item) for item in decision_data.get("alternatives", [])
        ]
        
        # Create decision record
        decision_record = Decision(
            id=decision_id,
            tenant_id=tenant_id,
            decision_type=request.decision_type,
            actor=request.actor,
            context=request.context,
            options=[opt.model_dump() for opt in request.options],
            constraints=request.constraints,
            policy_version=policy.version if policy else None,
            trace_id=request.trace_id,
            time_budget_ms=request.time_budget_ms,
            recommended_option_id=decision_data["recommended_option_id"],
            confidence=calibrated_confidence,
            explanation=decision_data["explanation"],
            evidence=[e.model_dump() for e in evidence],
            alternatives=[a.model_dump() for a in alternatives],
            required_approval=requires_approval,
            expires_at=expires_at,
            processing_time_ms=processing_time,
            model_version=self.llm_client.model if self.llm_client.is_available() else "fallback"
        )
        
        self.db.add(decision_record)
        self.db.commit()
        
        # Return response
        return DecisionResponse(
            decision_id=decision_id,
            recommended_option_id=decision_data["recommended_option_id"],
            confidence=calibrated_confidence,
            explanation=decision_data["explanation"],
            evidence=evidence,
            alternatives=alternatives,
            required_approval=requires_approval,
            expires_at=expires_at,
            processing_time_ms=processing_time
        )
    
    async def _make_ai_decision(
        self,
        decision_type: str,
        context: Dict[str, Any],
        options: List[OptionSchema]
    ) -> Dict[str, Any]:
        """
        Make decision using AI.
        
        Args:
            decision_type: Type of decision
            context: Decision context
            options: Available options
            
        Returns:
            Decision data from AI
        """
        system_prompt = get_system_prompt()
        user_prompt = get_decision_prompt(
            decision_type,
            context,
            [opt.model_dump() for opt in options]
        )
        
        return await self.llm_client.generate_decision(system_prompt, user_prompt)
    
    def get_decision(self, decision_id: str, tenant_id: str) -> Decision:
        """
        Retrieve a decision record.
        
        Args:
            decision_id: Decision identifier
            tenant_id: Tenant identifier
            
        Returns:
            Decision record
            
        Raises:
            Exception: If decision not found or access denied
        """
        decision = self.db.query(Decision).filter(
            Decision.id == decision_id,
            Decision.tenant_id == tenant_id
        ).first()
        
        if not decision:
            raise Exception("Decision not found or access denied")
        
        return decision

"""Policy enforcement for decision guardrails."""
from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from backend.models import Policy
from backend.schemas.decision import OptionSchema


class PolicyEnforcer:
    """Enforce policies and guardrails on decisions."""
    
    def __init__(self, db: Session):
        """Initialize with database session."""
        self.db = db
    
    def get_active_policy(
        self,
        tenant_id: str,
        decision_type: str,
        version: Optional[str] = None
    ) -> Optional[Policy]:
        """
        Get active policy for decision type.
        
        Args:
            tenant_id: Tenant identifier
            decision_type: Type of decision
            version: Specific policy version (optional)
            
        Returns:
            Active policy or None
        """
        query = self.db.query(Policy).filter(
            Policy.tenant_id == tenant_id,
            Policy.decision_type == decision_type,
            Policy.is_active == True
        )
        
        if version:
            query = query.filter(Policy.version == version)
        
        # Get most recent policy
        return query.order_by(Policy.created_at.desc()).first()
    
    def filter_options(
        self,
        options: List[OptionSchema],
        policy: Optional[Policy]
    ) -> List[OptionSchema]:
        """
        Filter options based on policy allowlist/denylist.
        
        Args:
            options: All available options
            policy: Active policy
            
        Returns:
            Filtered list of options
        """
        if not policy:
            return options
        
        filtered = []
        
        for option in options:
            # Check denylist first
            if policy.denylist_actions and option.id in policy.denylist_actions:
                continue
            
            # Check allowlist
            if policy.allowlist_actions:
                if option.id in policy.allowlist_actions:
                    filtered.append(option)
            else:
                # No allowlist means all non-denylisted options are allowed
                filtered.append(option)
        
        return filtered
    
    def validate_recommendation(
        self,
        recommended_option_id: str,
        confidence: float,
        policy: Optional[Policy]
    ) -> tuple[bool, Optional[str]]:
        """
        Validate that recommendation complies with policy.
        
        Args:
            recommended_option_id: ID of recommended option
            confidence: Confidence score
            policy: Active policy
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not policy:
            return True, None
        
        # Check if option is in denylist
        if policy.denylist_actions and recommended_option_id in policy.denylist_actions:
            return False, f"Option '{recommended_option_id}' is forbidden by policy"
        
        # Check if option is in allowlist (if allowlist exists)
        if policy.allowlist_actions and recommended_option_id not in policy.allowlist_actions:
            return False, f"Option '{recommended_option_id}' is not in policy allowlist"
        
        # Check minimum confidence threshold
        if confidence < policy.min_confidence_threshold:
            return False, f"Confidence {confidence:.2f} below minimum threshold {policy.min_confidence_threshold:.2f}"
        
        return True, None
    
    def requires_approval(
        self,
        confidence: float,
        policy: Optional[Policy]
    ) -> bool:
        """
        Determine if human approval is required.
        
        Args:
            confidence: Decision confidence
            policy: Active policy
            
        Returns:
            True if approval required
        """
        if not policy:
            return False
        
        # Always require approval if policy says so
        if policy.require_human_approval:
            return True
        
        # Require approval if confidence below threshold
        if policy.approval_confidence_threshold is not None:
            return confidence < policy.approval_confidence_threshold
        
        return False
    
    def sanitize_context(
        self,
        context: Dict[str, Any],
        policy: Optional[Policy]
    ) -> Dict[str, Any]:
        """
        Sanitize context based on PII handling rules.
        
        Args:
            context: Original context
            policy: Active policy
            
        Returns:
            Sanitized context
        """
        if not policy or not policy.pii_handling_rules:
            return context
        
        sanitized = context.copy()
        rules = policy.pii_handling_rules
        
        # Apply PII handling rules
        if rules.get("strip_emails"):
            sanitized = self._strip_emails(sanitized)
        
        if rules.get("anonymize_ips"):
            sanitized = self._anonymize_ips(sanitized)
        
        if rules.get("redact_fields"):
            for field in rules["redact_fields"]:
                if field in sanitized:
                    sanitized[field] = "[REDACTED]"
        
        return sanitized
    
    @staticmethod
    def _strip_emails(data: Dict[str, Any]) -> Dict[str, Any]:
        """Remove email addresses from data."""
        import re
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        
        def strip_recursive(obj):
            if isinstance(obj, dict):
                return {k: strip_recursive(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [strip_recursive(item) for item in obj]
            elif isinstance(obj, str):
                return re.sub(email_pattern, "[EMAIL]", obj)
            return obj
        
        return strip_recursive(data)
    
    @staticmethod
    def _anonymize_ips(data: Dict[str, Any]) -> Dict[str, Any]:
        """Anonymize IP addresses."""
        import re
        ip_pattern = r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b'
        
        def anonymize_recursive(obj):
            if isinstance(obj, dict):
                return {k: anonymize_recursive(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [anonymize_recursive(item) for item in obj]
            elif isinstance(obj, str):
                return re.sub(ip_pattern, "XXX.XXX.XXX.XXX", obj)
            return obj
        
        return anonymize_recursive(data)

"""Confidence scoring for decisions."""
from typing import Dict, List, Any
from sqlalchemy.orm import Session
from backend.models import Decision, Feedback


class ConfidenceScorer:
    """Calculate and calibrate confidence scores."""
    
    def __init__(self, db: Session):
        """Initialize with database session for historical data."""
        self.db = db
    
    def calculate_confidence(
        self,
        base_confidence: float,
        decision_type: str,
        context: Dict[str, Any]
    ) -> float:
        """
        Calculate calibrated confidence score.
        
        Args:
            base_confidence: AI-generated confidence
            decision_type: Type of decision
            context: Decision context
            
        Returns:
            Calibrated confidence score (0-1)
        """
        # Start with base confidence
        confidence = base_confidence
        
        # Adjust based on context completeness
        completeness_score = self._assess_context_completeness(context)
        confidence *= completeness_score
        
        # Adjust based on historical accuracy for this decision type
        historical_adjustment = self._get_historical_accuracy(decision_type)
        if historical_adjustment > 0:
            confidence = (confidence + historical_adjustment) / 2
        
        # Ensure within bounds
        return max(0.0, min(1.0, confidence))
    
    def _assess_context_completeness(self, context: Dict[str, Any]) -> float:
        """
        Assess how complete the context is.
        
        Args:
            context: Decision context
            
        Returns:
            Completeness score (0.5-1.0)
        """
        if not context:
            return 0.5
        
        # Count non-null, non-empty values
        meaningful_values = sum(
            1 for v in context.values()
            if v is not None and v != "" and v != []
        )
        
        # More complete context = higher score
        # Scale from 0.7 to 1.0 based on number of fields
        if meaningful_values == 0:
            return 0.5
        elif meaningful_values <= 2:
            return 0.7
        elif meaningful_values <= 4:
            return 0.85
        else:
            return 1.0
    
    def _get_historical_accuracy(self, decision_type: str) -> float:
        """
        Get historical accuracy for this decision type.
        
        Args:
            decision_type: Type of decision
            
        Returns:
            Historical accuracy (0-1) or 0 if no data
        """
        try:
            # Get recent decisions with feedback
            recent_decisions = (
                self.db.query(Decision)
                .filter(Decision.decision_type == decision_type)
                .join(Feedback)
                .limit(100)
                .all()
            )
            
            if not recent_decisions:
                return 0.0
            
            # Calculate success rate from feedback
            success_count = sum(
                1 for d in recent_decisions
                if d.feedback and any(f.outcome == "success" for f in d.feedback)
            )
            
            return success_count / len(recent_decisions)
            
        except Exception as e:
            # If error querying history, don't adjust
            print(f"Error getting historical accuracy: {e}")
            return 0.0
    
    def should_require_approval(
        self,
        confidence: float,
        policy_threshold: float = None
    ) -> bool:
        """
        Determine if human approval is required based on confidence.
        
        Args:
            confidence: Calculated confidence
            policy_threshold: Policy-defined threshold
            
        Returns:
            True if approval required
        """
        if policy_threshold is None:
            policy_threshold = 0.7  # Default threshold
        
        return confidence < policy_threshold

"""OpenAI LLM client for decision reasoning."""
import openai
import json
from typing import Dict, List, Any, Optional
from backend.config import settings
import backoff


class LLMClient:
    """Client for interacting with OpenAI API."""
    
    def __init__(self):
        """Initialize OpenAI client."""
        self.api_key = settings.openai_api_key
        self.model = settings.openai_model
        self.max_tokens = settings.openai_max_tokens
        self.temperature = settings.openai_temperature
        
        if self.api_key:
            openai.api_key = self.api_key
    
    def is_available(self) -> bool:
        """Check if AI reasoning is available."""
        return bool(self.api_key) and settings.enable_ai_reasoning
    
    @backoff.on_exception(
        backoff.expo,
        (openai.RateLimitError, openai.APIConnectionError),
        max_tries=3
    )
    async def generate_decision(
        self,
        system_prompt: str,
        user_prompt: str
    ) -> Dict[str, Any]:
        """
        Generate decision recommendation using OpenAI.
        
        Args:
            system_prompt: System instructions
            user_prompt: User query with context and options
            
        Returns:
            Decision response dictionary
            
        Raises:
            Exception: If API call fails or response is invalid
        """
        if not self.is_available():
            raise Exception("AI reasoning is not available. Check OpenAI API key configuration.")
        
        try:
            response = openai.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                max_tokens=self.max_tokens,
                temperature=self.temperature,
                response_format={"type": "json_object"}  # Force JSON response
            )
            
            # Extract and parse response
            content = response.choices[0].message.content
            decision_data = json.loads(content)
            
            # Validate required fields
            required_fields = ["recommended_option_id", "confidence", "explanation"]
            for field in required_fields:
                if field not in decision_data:
                    raise ValueError(f"Missing required field: {field}")
            
            # Ensure confidence is in valid range
            decision_data["confidence"] = max(0.0, min(1.0, float(decision_data["confidence"])))
            
            return decision_data
            
        except json.JSONDecodeError as e:
            raise Exception(f"Failed to parse AI response as JSON: {e}")
        except openai.OpenAIError as e:
            raise Exception(f"OpenAI API error: {e}")
    
    def generate_fallback_decision(
        self,
        options: List[Dict[str, Any]],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate a simple fallback decision when AI is unavailable.
        Uses basic heuristics.
        
        Args:
            options: Available options
            context: Decision context
            
        Returns:
            Basic decision response
        """
        # Simple heuristic: choose first option with lowest risk or first option
        selected_option = options[0]
        
        for option in options:
            if option.get("risk", 1.0) < selected_option.get("risk", 1.0):
                selected_option = option
        
        return {
            "recommended_option_id": selected_option["id"],
            "confidence": 0.5,  # Low confidence for fallback
            "explanation": "Recommendation based on basic heuristics (AI reasoning unavailable)",
            "evidence": [],
            "alternatives": [
                {"option_id": opt["id"], "confidence": 0.3, "reason": "Alternative option"}
                for opt in options if opt["id"] != selected_option["id"]
            ][:3]
        }

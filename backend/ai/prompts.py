"""Prompt templates for different decision types."""
from typing import Dict, List, Any


def get_system_prompt() -> str:
    """Get the base system prompt for decision reasoning."""
    return """You are an expert decision-making AI assistant. Your role is to analyze context, 
evaluate options, and recommend the best course of action with clear reasoning.

Guidelines:
1. Analyze all provided context carefully
2. Consider each option's pros and cons
3. Provide clear, actionable reasoning
4. Identify key evidence that supports your recommendation
5. Assign confidence based on information quality and certainty
6. Be concise but thorough

Always structure your response as JSON with:
- recommended_option_id: The ID of the best option
- confidence: A score between 0 and 1
- explanation: A clear, concise explanation (2-3 sentences)
- evidence: List of key factors that influenced the decision
- alternatives: Other viable options with brief reasoning
"""


def get_decision_prompt(decision_type: str, context: Dict[str, Any], options: List[Dict[str, Any]]) -> str:
    """
    Generate decision prompt based on type and context.
    
    Args:
        decision_type: Type of decision
        context: Context data
        options: Available options
        
    Returns:
        Formatted prompt string
    """
    # Format options
    options_text = "\n".join([
        f"{i+1}. [{opt['id']}] {opt['label']}"
        + (f"\n   Attributes: {opt.get('attributes', {})}" if opt.get('attributes') else "")
        + (f"\n   Cost: {opt.get('cost')}" if opt.get('cost') is not None else "")
        + (f"\n   Risk: {opt.get('risk')}" if opt.get('risk') is not None else "")
        for i, opt in enumerate(options)
    ])
    
    # Format context
    context_text = "\n".join([f"- {k}: {v}" for k, v in context.items()])
    
    # Decision type specific instructions
    type_specific = get_type_specific_instructions(decision_type)
    
    prompt = f"""Decision Type: {decision_type}

{type_specific}

Context:
{context_text}

Available Options:
{options_text}

Task: Analyze the context and recommend the best option. Provide your response as valid JSON.
"""
    
    return prompt


def get_type_specific_instructions(decision_type: str) -> str:
    """Get decision type specific instructions."""
    instructions = {
        "alert_triage": """
For alert triage, consider:
- Severity and urgency of the alert
- Service criticality and customer impact
- Historical patterns and false positive rate
- Available on-call resources
- Time of day and current incident load
""",
        "ticket_prioritization": """
For ticket prioritization, consider:
- Customer tier and SLA requirements
- Business impact and urgency
- Estimated effort and complexity
- Team capacity and expertise
- Dependencies on other work
""",
        "risk_assessment": """
For risk assessment, consider:
- Probability and potential impact
- Regulatory and compliance requirements
- Historical incidents and patterns
- Mitigation cost vs. risk cost
- Stakeholder concerns
""",
        "customer_support": """
For customer support decisions, consider:
- Customer sentiment and urgency
- Issue complexity and estimated resolution time
- Agent expertise and availability
- Similar past issues and resolutions
- Customer lifetime value
""",
        "sales_prioritization": """
For sales prioritization, consider:
- Deal size and conversion probability
- Sales cycle stage and momentum
- Competitor presence and urgency
- Customer fit and long-term value
- Resource requirements
"""
    }
    
    return instructions.get(decision_type, "Analyze the situation carefully and make the best recommendation.")


def format_evidence_extraction_prompt(context: Dict[str, Any], recommended_option: str) -> str:
    """
    Generate prompt for extracting evidence.
    
    Args:
        context: Decision context
        recommended_option: The option that was recommended
        
    Returns:
        Evidence extraction prompt
    """
    return f"""Given this recommendation: "{recommended_option}"

And this context:
{context}

Extract the top 3-5 pieces of evidence that most strongly support this recommendation.
Format each as: {{"source": "field_name", "value": actual_value, "weight": 0.0-1.0}}

Return only the JSON array of evidence.
"""

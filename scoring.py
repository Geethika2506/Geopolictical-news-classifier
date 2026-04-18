"""
Deterministic scoring functions for risk calculation.
All scoring is done post-LLM to ensure reproducibility and auditability.
"""

from config import RISK_WEIGHTS, CONFIDENCE_WEIGHTS


def compute_risk_score(
    physical_score: float,
    escalation_score: float,
    evidence_score: float
) -> float:
    """
    Compute the final risk score using weighted formula.
    
    Formula: risk_score = 0.45 * physical + 0.35 * escalation + 0.20 * evidence
    
    Args:
        physical_score: Score for physical disruption evidence (0-1)
        escalation_score: Score for escalation signal strength (0-1)
        evidence_score: Score for evidence quality (0-1)
        
    Returns:
        Risk score rounded to 2 decimal places, clipped to [0.0, 1.0]
    """
    # Handle potential None or NaN values
    physical = float(physical_score) if physical_score is not None else 0.0
    escalation = float(escalation_score) if escalation_score is not None else 0.0
    evidence = float(evidence_score) if evidence_score is not None else 0.0
    
    # Apply weighted formula
    risk_score = (
        RISK_WEIGHTS["physical"] * physical +
        RISK_WEIGHTS["escalation"] * escalation +
        RISK_WEIGHTS["evidence"] * evidence
    )
    
    # Clip to valid range and round
    risk_score = max(0.0, min(1.0, risk_score))
    return round(risk_score, 2)


def compute_confidence(
    evidence_score: float,
    signal_score: float,
    model_score: float
) -> tuple:
    """
    Compute confidence score and category from weighted scores.
    
    Formula: confidence_score = 0.5 * evidence + 0.3 * signal + 0.2 * model
    
    Mapping:
        >= 0.70 → 'high'
        >= 0.40 → 'medium'
        < 0.40  → 'low'
    
    Args:
        evidence_score: Score for evidence quality (0-1)
        signal_score: Score for signal consistency (0-1)
        model_score: Score for model certainty (0-1)
        
    Returns:
        Tuple of (confidence_score: float 0-1, category: str)
    """
    # Handle potential None or NaN values
    evidence = float(evidence_score) if evidence_score is not None else 0.0
    signal = float(signal_score) if signal_score is not None else 0.0
    model = float(model_score) if model_score is not None else 0.0
    
    # Apply weighted formula
    confidence_score = (
        CONFIDENCE_WEIGHTS["evidence"] * evidence +
        CONFIDENCE_WEIGHTS["signal"] * signal +
        CONFIDENCE_WEIGHTS["model"] * model
    )
    
    # Map to category
    if confidence_score >= 0.70:
        category = "high"
    elif confidence_score >= 0.40:
        category = "medium"
    else:
        category = "low"
    
    return round(confidence_score, 2), category

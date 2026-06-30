"""
Confidence scoring engine.
Assigns deterministic confidence weights based on source hierarchy and extraction reliability.
"""
from typing import Dict

DEFAULT_SOURCE_CONFIDENCE: Dict[str, float] = {
    "ATS JSON": 0.95,
    "Recruiter CSV": 0.92,
    "Resume": 0.90,
    "LinkedIn": 0.85,
    "GitHub": 0.80,
    "Recruiter Notes": 0.60,
}


def get_source_confidence(source_type: str) -> float:
    """
    Returns the confidence score for a given source type.
    Defaults to 0.70 for unknown source types.
    """
    if not source_type:
        return 0.70
    # Match exact or partial substring
    for key, score in DEFAULT_SOURCE_CONFIDENCE.items():
        if key.lower() in source_type.lower() or source_type.lower() in key.lower():
            return score
    return 0.70

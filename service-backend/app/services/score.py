from typing import Optional
from app.businessRules.score_rules import ScoreRules


def compute_score(evidence_url: Optional[str], release) -> int:
    """Compute the evidence score using the business rules module."""
    return ScoreRules.calculate_score(evidence_url)

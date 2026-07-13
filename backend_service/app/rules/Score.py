from ..models.Release import Release as model_release
from typing import Optional

def compute_score(evidence_url: Optional[str], release: model_release.Release) -> int:
    # Simple deterministic scoring rules documented in README
    if not evidence_url:
        return 0
    url = evidence_url.lower()
    score = 0
    if url.startswith('http'):
        score += 30
    if 'report' in url:
        score += 20
    if 'pass' in url or 'passed' in url:
        score += 50
    return min(100, score)

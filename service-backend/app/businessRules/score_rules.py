from typing import Optional


class ScoreRules:

    @staticmethod
    def calculate_score(evidence_url: Optional[str]) -> int:
        """
        Calculate a deterministic evidence score based on the evidence URL.
        """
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
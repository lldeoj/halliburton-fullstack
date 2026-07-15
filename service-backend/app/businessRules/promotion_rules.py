from datetime import datetime
from typing import Optional, Dict, Any
import pytz


class PromotionRules:
    """Business rules for release promotion validation."""

    @staticmethod
    def can_promote_from_dev() -> tuple[bool, Optional[str]]:
        """
        Rule 1: DEV environment can always be promoted to PRE-PROD.
        Returns: (is_allowed, error_message)
        """
        return True, None

    @staticmethod
    def can_promote_from_pre_prod(
        approvals_count: int,
        release_score: int,
        policy: Dict[str, Any],
    ) -> tuple[bool, Optional[str]]:
        """
        Rule 2: PRE-PROD to PROD requires:
        - approvals >= policy.minApprovals
        - score >= policy.minScore
        - current time is outside freeze windows
        
        Returns: (is_allowed, error_message)
        """
        # Check approvals
        min_approvals = policy.get('minApprovals', 1)
        if approvals_count < min_approvals:
            return False, f'Insufficient approvals. Total: {approvals_count} Requested: {min_approvals}'

        # Check score
        min_score = policy.get('minScore', 70)
        if release_score < min_score:
            return False, f'Evidence score below policy. Total: {release_score} Requested: {min_score}'

        # Check freeze windows
        is_frozen, freeze_message = PromotionRules._is_in_freeze_window(policy)
        if is_frozen:
            return False, freeze_message

        return True, None

    @staticmethod
    def _is_in_freeze_window(policy: Dict[str, Any]) -> tuple[bool, str]:
        """
        Check if current time is within any freeze window for PROD environment.
        Returns: (is_frozen, message)
        """
        freeze_windows = policy.get('freezeWindows', [])
        timezone_str = policy.get('timezone', 'UTC')

        try:
            tz = pytz.timezone(timezone_str)
        except Exception:
            tz = pytz.UTC

        now = datetime.now(tz)
        current_time = now.time()

        for window in freeze_windows:
            if window.get('env') != 'PROD':
                continue

            start_str = window.get('start', '00:00')
            end_str = window.get('end', '23:59')

            start_time = datetime.strptime(start_str, '%H:%M').time()
            end_time = datetime.strptime(end_str, '%H:%M').time()

            if start_time <= current_time <= end_time:
                return True, f'Promote blocked. Freeze window {start_str}-{end_str} (timezone: {timezone_str})'

        return False, None

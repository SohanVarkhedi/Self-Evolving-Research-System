"""
Tests for the Feedback Analyzer.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from services.feedback_analyzer import (
    compute_engagement_score,
    classify_engagement,
)


class TestEngagementScoring:
    """Tests for the engagement scoring formula."""

    def test_zero_engagement(self):
        score = compute_engagement_score(time_spent=0, clicks=0, scroll_depth=0)
        assert score == 0.0

    def test_max_engagement(self):
        score = compute_engagement_score(
            time_spent=300, clicks=10, scroll_depth=1.0,
            copy_event=5, revisit_count=5,
        )
        assert score == 1.0

    def test_bounce(self):
        """< 5 seconds should trigger bounce penalty."""
        score = compute_engagement_score(time_spent=2, clicks=0, scroll_depth=0.1)
        assert score < 0.1

    def test_moderate_engagement(self):
        score = compute_engagement_score(
            time_spent=60, clicks=2, scroll_depth=0.5,
        )
        assert 0.15 < score < 0.6

    def test_high_time_spent(self):
        """300+ seconds should be capped at 1.0 for time component."""
        score1 = compute_engagement_score(time_spent=300)
        score2 = compute_engagement_score(time_spent=600)
        assert score1 == score2  # capped

    def test_classification(self):
        assert classify_engagement(0.0) == "bounced"
        assert classify_engagement(0.05) == "bounced"
        assert classify_engagement(0.15) == "low"
        assert classify_engagement(0.35) == "moderate"
        assert classify_engagement(0.55) == "engaged"
        assert classify_engagement(0.85) == "highly_engaged"

    def test_copy_events_boost(self):
        """Copy events should increase engagement."""
        score_without = compute_engagement_score(time_spent=60, scroll_depth=0.5)
        score_with = compute_engagement_score(time_spent=60, scroll_depth=0.5, copy_event=3)
        assert score_with > score_without

    def test_revisit_boost(self):
        """Revisits should increase engagement."""
        score_without = compute_engagement_score(time_spent=60)
        score_with = compute_engagement_score(time_spent=60, revisit_count=3)
        assert score_with > score_without

    def test_score_bounds(self):
        """Score should always be between 0 and 1."""
        for t in [0, 1, 5, 30, 60, 120, 300, 999]:
            for c in [0, 1, 5, 20]:
                for s in [0, 0.5, 1.0]:
                    score = compute_engagement_score(t, c, s)
                    assert 0 <= score <= 1, f"Score {score} out of bounds for t={t}, c={c}, s={s}"

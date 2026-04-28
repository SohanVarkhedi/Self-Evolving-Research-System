"""
Tests for the Interaction tracking system.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
AUTH = ("demo", "demo")


class TestTrackInteraction:
    """Tests for the /track-interaction endpoint."""

    def test_track_basic(self):
        response = client.post(
            "/api/track-interaction",
            json={
                "query": "What is machine learning?",
                "time_spent": 60.0,
                "scroll_depth": 0.5,
            },
            auth=AUTH,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert "engagement_score" in data
        assert 0 <= data["engagement_score"] <= 1

    def test_track_with_click(self):
        response = client.post(
            "/api/track-interaction",
            json={
                "query": "Deep learning",
                "clicked_result": "doc-02",
                "time_spent": 120.0,
                "scroll_depth": 0.8,
            },
            auth=AUTH,
        )
        data = response.json()
        assert data["engagement_score"] > 0.3  # decent engagement

    def test_track_bounce(self):
        """Quick bounce should result in low engagement."""
        response = client.post(
            "/api/track-interaction",
            json={
                "query": "test bounce",
                "time_spent": 2.0,
                "scroll_depth": 0.05,
            },
            auth=AUTH,
        )
        data = response.json()
        assert data["engagement_score"] < 0.2

    def test_track_high_engagement(self):
        """Long time + deep scroll + copy should be high engagement."""
        response = client.post(
            "/api/track-interaction",
            json={
                "query": "Deep study topic",
                "time_spent": 250.0,
                "scroll_depth": 0.95,
                "copy_event": 3,
            },
            auth=AUTH,
        )
        data = response.json()
        assert data["engagement_score"] > 0.5

    def test_track_empty_body(self):
        response = client.post(
            "/api/track-interaction",
            json={},
            auth=AUTH,
        )
        assert response.status_code == 200

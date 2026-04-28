"""
Tests for the Recommendation engine.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)
AUTH = ("demo", "demo")


class TestRecommendations:
    """Tests for the /recommend endpoint."""

    def test_recommend_basic(self):
        response = client.get("/api/recommend", auth=AUTH)
        assert response.status_code == 200
        data = response.json()
        assert "next_topics" in data
        assert "related_concepts" in data
        assert "knowledge_gaps" in data

    def test_recommend_has_topics(self):
        response = client.get("/api/recommend", auth=AUTH)
        data = response.json()
        next_topics = data["next_topics"]
        assert len(next_topics) > 0
        for topic in next_topics:
            assert "topic" in topic
            assert "reason" in topic
            assert "score" in topic

    def test_recommend_knowledge_gaps(self):
        response = client.get("/api/recommend", auth=AUTH)
        data = response.json()
        gaps = data["knowledge_gaps"]
        # Demo user has topic weights but not all topics
        assert isinstance(gaps, list)

    def test_research_path(self):
        response = client.get("/api/research-path", auth=AUTH)
        assert response.status_code == 200
        data = response.json()
        assert "graph" in data
        assert "nodes" in data["graph"]
        assert "edges" in data["graph"]
        assert "learning_path" in data

    def test_research_path_has_seeded_edges(self):
        response = client.get("/api/research-path", auth=AUTH)
        data = response.json()
        edges = data["graph"]["edges"]
        assert len(edges) > 0  # seeded edges should be present

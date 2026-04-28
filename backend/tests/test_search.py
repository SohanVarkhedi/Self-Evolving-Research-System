"""
Tests for the Search endpoint and query pipeline.
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient
from main import app
from database import init_db

client = TestClient(app)

# Demo credentials
AUTH = ("demo", "demo")


class TestQueryProcessor:
    """Tests for the query processor module."""

    def test_classify_intent_explain(self):
        from services.query_processor import classify_intent
        assert classify_intent("What is machine learning?") == "explain"
        assert classify_intent("Explain deep learning") == "explain"
        assert classify_intent("How does backpropagation work?") == "explain"

    def test_classify_intent_code(self):
        from services.query_processor import classify_intent
        assert classify_intent("Write a function for sorting") == "code"
        assert classify_intent("Implement gradient descent in Python") == "code"

    def test_classify_intent_summarize(self):
        from services.query_processor import classify_intent
        assert classify_intent("Give me a summary of NLP") == "summarize"
        assert classify_intent("TLDR of reinforcement learning") == "summarize"

    def test_classify_intent_structured(self):
        from services.query_processor import classify_intent
        assert classify_intent("Compare CNN and RNN") == "structured"
        assert classify_intent("List the steps for model training") == "structured"

    def test_extract_topics(self):
        from services.query_processor import extract_topics
        topics = extract_topics("What is deep learning and neural networks?")
        assert "deep learning" in topics

    def test_extract_topics_general(self):
        from services.query_processor import extract_topics
        topics = extract_topics("How is the weather?")
        assert topics == ["general"]

    def test_process_query(self):
        from services.query_processor import process_query
        result = process_query("Explain machine learning basics", "auto", "beginner")
        assert result["intent"] == "explain"
        assert "machine learning" in result["topics"]
        assert result["complexity"] == "beginner"

    def test_sanitize_xss(self):
        from services.query_processor import process_query
        result = process_query("<script>alert('xss')</script> ML", "auto")
        assert "<script>" not in result["sanitized_query"]


class TestSearchEndpoint:
    """Tests for the /search API endpoint."""

    def test_search_basic(self):
        response = client.post(
            "/api/search",
            json={"query": "What is machine learning?"},
            auth=AUTH,
        )
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert data["intent"] == "explain"
        assert len(data["answer"]) > 0

    def test_search_with_mode(self):
        response = client.post(
            "/api/search",
            json={"query": "Neural networks", "mode": "summarize"},
            auth=AUTH,
        )
        assert response.status_code == 200
        data = response.json()
        assert data["intent"] == "summarize"

    def test_search_has_scores(self):
        response = client.post(
            "/api/search",
            json={"query": "Deep learning architectures"},
            auth=AUTH,
        )
        data = response.json()
        assert "confidence_score" in data
        assert "relevance_score" in data
        assert "quality_grade" in data
        assert 0 <= data["confidence_score"] <= 1

    def test_search_empty_query(self):
        response = client.post(
            "/api/search",
            json={"query": ""},
            auth=AUTH,
        )
        assert response.status_code == 422  # validation error

    def test_search_returns_session_id(self):
        response = client.post(
            "/api/search",
            json={"query": "Python programming"},
            auth=AUTH,
        )
        data = response.json()
        assert "session_id" in data
        assert len(data["session_id"]) > 0

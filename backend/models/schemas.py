"""
EvoResearch Pydantic Schemas
Request/response models for API validation.
"""
from __future__ import annotations
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


# ── Search ───────────────────────────────────────────────────

class SearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=2000)
    mode: str = Field(default="auto", description="explain | summarize | code | structured | auto")
    session_id: str = Field(default="")


class SourceDocument(BaseModel):
    id: str
    title: str
    snippet: str
    relevance_score: float
    source: str = ""


class SearchResponse(BaseModel):
    query: str
    intent: str
    answer: str
    sources: list[SourceDocument] = []
    confidence_score: float = 0.0
    relevance_score: float = 0.0
    quality_grade: str = "B"
    recommended_topics: list[str] = []
    session_id: str = ""


# ── Interaction Tracking ─────────────────────────────────────

class TrackInteractionRequest(BaseModel):
    query: str = ""
    clicked_result: str = ""
    time_spent: float = 0.0
    scroll_depth: float = 0.0
    copy_event: int = 0
    session_id: str = ""


class TrackInteractionResponse(BaseModel):
    status: str = "ok"
    engagement_score: float = 0.0


# ── Recommendations ──────────────────────────────────────────

class RecommendationResponse(BaseModel):
    next_topics: list[TopicSuggestion] = []
    related_concepts: list[str] = []
    knowledge_gaps: list[str] = []


class TopicSuggestion(BaseModel):
    topic: str
    reason: str
    score: float = 0.0


# Fix forward reference
RecommendationResponse.model_rebuild()


# ── User Profile ─────────────────────────────────────────────

class UserProfileResponse(BaseModel):
    user_id: str
    username: str
    user_level: str
    preferences: dict = {}
    topic_weights: dict = {}
    total_interactions: int = 0
    member_since: str = ""


class UpdateProfileRequest(BaseModel):
    user_level: Optional[str] = None
    preferences: Optional[dict] = None


# ── Analytics ────────────────────────────────────────────────

class AnalyticsResponse(BaseModel):
    top_interests: list[dict] = []
    engagement_trend: list[dict] = []
    activity_heatmap: list[dict] = []
    learning_trends: list[dict] = []
    total_queries: int = 0
    avg_engagement: float = 0.0
    total_time_spent: float = 0.0


# ── Research Path ────────────────────────────────────────────

class ResearchPathResponse(BaseModel):
    nodes: list[dict] = []
    edges: list[dict] = []


# ── Auth ─────────────────────────────────────────────────────

class RegisterRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    password: str = Field(..., min_length=4, max_length=100)


class LoginResponse(BaseModel):
    status: str
    user_id: str
    username: str

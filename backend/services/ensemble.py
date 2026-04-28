"""
EvoResearch Multi-Model Ensemble
Combines LLM generation confidence, retrieval relevance,
and statistical anomaly checks into unified quality scores.
"""
import math
from typing import Optional


def compute_confidence_score(
    retrieval_scores: list[float],
    query_topic_match: bool,
    response_length: int,
    tokens_used: int = 0,
) -> float:
    """
    Compute a confidence score for the generated response.

    Factors:
    - Retrieval relevance (avg similarity of top docs)
    - Topic match (did query topics match retrieved docs)
    - Response completeness (length heuristic)
    """
    # Retrieval quality: average of top doc scores
    if retrieval_scores:
        retrieval_conf = sum(retrieval_scores[:3]) / min(len(retrieval_scores), 3)
    else:
        retrieval_conf = 0.3  # low confidence without sources

    # Topic match bonus
    topic_bonus = 0.15 if query_topic_match else 0.0

    # Response length heuristic (too short = low quality)
    if response_length < 50:
        length_factor = 0.3
    elif response_length < 200:
        length_factor = 0.6
    elif response_length < 1000:
        length_factor = 0.85
    else:
        length_factor = 0.95

    confidence = (
        0.40 * retrieval_conf
        + 0.20 * length_factor
        + 0.25 * min(retrieval_conf + 0.3, 1.0)  # boosted retrieval
        + 0.15 * (0.5 + topic_bonus)
    )

    return round(min(max(confidence, 0.0), 1.0), 4)


def compute_relevance_score(
    query_topics: list[str],
    response_text: str,
    source_scores: list[float],
) -> float:
    """
    Compute how relevant the response is to the original query.

    Uses:
    - Source document relevance scores
    - Topic mention frequency in response
    """
    # Source relevance
    if source_scores:
        avg_source = sum(source_scores) / len(source_scores)
    else:
        avg_source = 0.4

    # Topic mention check
    response_lower = response_text.lower()
    mentions = sum(1 for t in query_topics if t.lower() in response_lower)
    mention_ratio = min(mentions / max(len(query_topics), 1), 1.0)

    relevance = 0.6 * avg_source + 0.4 * mention_ratio

    return round(min(max(relevance, 0.0), 1.0), 4)


def compute_quality_grade(
    confidence: float,
    relevance: float,
    engagement_history: Optional[float] = None,
) -> str:
    """
    Compute an overall quality grade (A+ to D).
    """
    combined = 0.45 * confidence + 0.45 * relevance
    if engagement_history is not None:
        combined = 0.40 * confidence + 0.40 * relevance + 0.20 * engagement_history

    if combined >= 0.85:
        return "A+"
    elif combined >= 0.75:
        return "A"
    elif combined >= 0.65:
        return "B+"
    elif combined >= 0.55:
        return "B"
    elif combined >= 0.45:
        return "C+"
    elif combined >= 0.35:
        return "C"
    return "D"


def detect_anomaly(
    current_engagement: float,
    historical_mean: float,
    historical_std: float,
) -> dict:
    """
    Statistical anomaly detection for interaction patterns.
    Uses z-score to flag unusual behavior.
    """
    if historical_std < 0.01:
        return {"is_anomaly": False, "z_score": 0.0, "type": "normal"}

    z = (current_engagement - historical_mean) / historical_std

    result = {
        "z_score": round(z, 3),
        "is_anomaly": abs(z) > 2.0,
        "type": "normal",
    }

    if z > 2.0:
        result["type"] = "unusually_high_engagement"
    elif z < -2.0:
        result["type"] = "unusually_low_engagement"

    return result


def ensemble_evaluate(
    query_topics: list[str],
    response_text: str,
    retrieval_scores: list[float],
    topic_match: bool,
    engagement_history: Optional[float] = None,
) -> dict:
    """
    Full ensemble evaluation pipeline.
    Returns confidence, relevance, quality grade, and anomaly info.
    """
    confidence = compute_confidence_score(
        retrieval_scores=retrieval_scores,
        query_topic_match=topic_match,
        response_length=len(response_text),
    )

    relevance = compute_relevance_score(
        query_topics=query_topics,
        response_text=response_text,
        source_scores=retrieval_scores,
    )

    grade = compute_quality_grade(confidence, relevance, engagement_history)

    return {
        "confidence_score": confidence,
        "relevance_score": relevance,
        "quality_grade": grade,
    }

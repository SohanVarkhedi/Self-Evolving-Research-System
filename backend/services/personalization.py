"""
EvoResearch Personalization Engine
Maintains dynamic user profiles, content-based filtering, and
weighted scoring for preference adaptation.
"""
import json
from collections import defaultdict
from sqlalchemy.orm import Session

from database import User, Interaction


def get_user_profile(user: User, db: Session) -> dict:
    """Build a comprehensive user profile from interaction history."""
    interactions = (
        db.query(Interaction)
        .filter(Interaction.user_id == user.id)
        .order_by(Interaction.timestamp.desc())
        .limit(200)
        .all()
    )

    # Compute topic weights from interaction history
    topic_weights = defaultdict(float)
    if user.topic_weights:
        topic_weights.update(user.topic_weights)

    intent_counts = defaultdict(int)
    total_engagement = 0.0

    for inter in interactions:
        if inter.query_intent:
            intent_counts[inter.query_intent] += 1
        total_engagement += inter.engagement_score

    # Determine preferred content format
    top_intent = max(intent_counts, key=intent_counts.get) if intent_counts else "explain"

    # Determine content complexity preference
    complexity_preference = user.user_level or "intermediate"

    return {
        "user_id": user.id,
        "user_level": complexity_preference,
        "topic_weights": dict(topic_weights),
        "preferred_format": top_intent,
        "total_interactions": len(interactions),
        "avg_engagement": total_engagement / max(len(interactions), 1),
        "preferences": user.preferences or {},
    }


def update_topic_weights(user: User, topics: list[str], engagement_score: float, db: Session):
    """
    Update user's topic interest weights based on new interaction.
    Uses exponential moving average for smooth updates.
    """
    alpha = 0.3  # learning rate for topic weight updates
    weights = user.topic_weights or {}

    for topic in topics:
        old_weight = weights.get(topic, 0.5)
        # EMA: new_weight = alpha * engagement + (1 - alpha) * old_weight
        new_weight = alpha * min(engagement_score, 1.0) + (1 - alpha) * old_weight
        weights[topic] = round(new_weight, 4)

    user.topic_weights = weights
    db.commit()


def infer_user_level(user: User, db: Session) -> str:
    """
    Infer user expertise level from interaction patterns.
    - Beginner: short queries, low engagement, few topics
    - Intermediate: moderate variety
    - Advanced: complex queries, many topics, high engagement
    """
    interactions = (
        db.query(Interaction)
        .filter(Interaction.user_id == user.id)
        .limit(50)
        .all()
    )

    if len(interactions) < 3:
        return user.user_level or "intermediate"

    avg_query_len = sum(len(i.query.split()) for i in interactions) / len(interactions)
    avg_engagement = sum(i.engagement_score for i in interactions) / len(interactions)
    unique_intents = len(set(i.query_intent for i in interactions if i.query_intent))

    score = 0
    if avg_query_len > 15:
        score += 1
    if avg_query_len > 30:
        score += 1
    if avg_engagement > 0.5:
        score += 1
    if avg_engagement > 0.75:
        score += 1
    if unique_intents >= 3:
        score += 1

    if score >= 4:
        return "advanced"
    elif score >= 2:
        return "intermediate"
    return "beginner"


def score_content_relevance(
    content_topics: list[str],
    user_weights: dict,
    base_relevance: float = 0.5
) -> float:
    """
    Score content relevance for a user using weighted topic matching.
    Returns a 0-1 relevance score.
    """
    if not content_topics or not user_weights:
        return base_relevance

    matched_weights = []
    for topic in content_topics:
        if topic in user_weights:
            matched_weights.append(user_weights[topic])

    if not matched_weights:
        return base_relevance * 0.7  # slight penalty for no match

    return min(1.0, base_relevance * 0.5 + sum(matched_weights) / len(matched_weights) * 0.5)

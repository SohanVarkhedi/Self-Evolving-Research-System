"""
EvoResearch Recommendation Engine
Generates next topics, related concepts, and knowledge gaps
using embedding similarity and research path analysis.
"""
import random
from collections import defaultdict
from sqlalchemy.orm import Session

from database import User, Interaction, TopicGraphEdge, Content
from services.query_processor import TOPIC_KEYWORDS


# All known topics (flat list)
ALL_TOPICS = list(TOPIC_KEYWORDS.keys())

# Topic relationships (semantic graph)
TOPIC_RELATIONS = {
    "machine learning": ["deep learning", "data science", "mathematics", "python"],
    "deep learning": ["machine learning", "natural language processing", "computer vision", "generative ai"],
    "natural language processing": ["deep learning", "generative ai", "data science"],
    "computer vision": ["deep learning", "robotics", "mathematics"],
    "reinforcement learning": ["machine learning", "robotics", "mathematics"],
    "generative ai": ["deep learning", "natural language processing", "ethics in ai"],
    "data science": ["machine learning", "python", "databases", "mathematics"],
    "python": ["data science", "web development", "machine learning"],
    "mathematics": ["machine learning", "deep learning", "data science"],
    "databases": ["data science", "web development", "cloud computing"],
    "cloud computing": ["databases", "web development", "python"],
    "ethics in ai": ["generative ai", "machine learning", "data science"],
    "robotics": ["reinforcement learning", "computer vision", "deep learning"],
    "web development": ["python", "databases", "cloud computing"],
}


def get_recommendations(user: User, db: Session) -> dict:
    """
    Generate personalized recommendations:
    - next_topics: topics the user should explore next
    - related_concepts: concepts related to recent interests
    - knowledge_gaps: important topics the user hasn't explored
    """
    # Get user's interaction history
    recent_interactions = (
        db.query(Interaction)
        .filter(Interaction.user_id == user.id)
        .order_by(Interaction.timestamp.desc())
        .limit(50)
        .all()
    )

    user_weights = user.topic_weights or {}

    # ── Next Topics ──────────────────────────────────────────
    next_topics = _compute_next_topics(user_weights, recent_interactions, db, user)

    # ── Related Concepts ─────────────────────────────────────
    related_concepts = _compute_related_concepts(user_weights)

    # ── Knowledge Gaps ───────────────────────────────────────
    knowledge_gaps = _compute_knowledge_gaps(user_weights)

    return {
        "next_topics": next_topics,
        "related_concepts": related_concepts,
        "knowledge_gaps": knowledge_gaps,
    }


def _compute_next_topics(
    user_weights: dict,
    interactions: list,
    db: Session,
    user: User
) -> list[dict]:
    """Suggest next topics based on transition probabilities and interest weights."""
    # Get recent topics
    recent_topics = []
    for inter in interactions[:10]:
        if inter.query_intent:
            # Extract topics from the query
            from services.query_processor import extract_topics
            topics = extract_topics(inter.query)
            recent_topics.extend(topics)

    # Find topics connected to recent interests
    candidates = defaultdict(float)
    for topic in recent_topics:
        related = TOPIC_RELATIONS.get(topic, [])
        for rel in related:
            if rel not in recent_topics:  # suggest new things
                candidates[rel] += 1.0

    # Also consider transition graph from DB
    edges = (
        db.query(TopicGraphEdge)
        .filter(TopicGraphEdge.user_id == user.id)
        .all()
    )
    for edge in edges:
        if edge.target_topic not in recent_topics:
            candidates[edge.target_topic] += edge.weight * 0.5

    # Score and rank
    suggestions = []
    for topic, score in sorted(candidates.items(), key=lambda x: -x[1]):
        # Boost if user has some interest but not too much
        user_weight = user_weights.get(topic, 0.0)
        adjusted_score = score * (1.0 + 0.3 * (1.0 - user_weight))

        reasons = []
        if topic in TOPIC_RELATIONS.get(recent_topics[0] if recent_topics else "", []):
            reasons.append(f"Related to your interest in {recent_topics[0]}")
        else:
            reasons.append("Expanding your knowledge breadth")

        suggestions.append({
            "topic": topic,
            "reason": reasons[0],
            "score": round(adjusted_score, 3),
        })

    # If no suggestions (cold start), suggest popular starting topics
    if not suggestions:
        starters = ["machine learning", "deep learning", "data science", "python", "generative ai"]
        suggestions = [
            {"topic": t, "reason": "Popular starting topic", "score": 0.8}
            for t in starters[:5]
        ]

    return suggestions[:5]


def _compute_related_concepts(user_weights: dict) -> list[str]:
    """Find concepts related to user's top interests."""
    if not user_weights:
        return ["neural networks", "data preprocessing", "model evaluation"]

    top_topics = sorted(user_weights, key=user_weights.get, reverse=True)[:3]
    related = set()
    for topic in top_topics:
        for rel in TOPIC_RELATIONS.get(topic, []):
            related.add(rel)
    related -= set(top_topics)  # exclude topics already top interests

    return list(related)[:6]


def _compute_knowledge_gaps(user_weights: dict) -> list[str]:
    """Identify important topics the user hasn't explored."""
    explored = set(user_weights.keys())
    all_set = set(ALL_TOPICS)
    unexplored = all_set - explored

    # Prioritize fundamental topics
    priority = ["mathematics", "data science", "python", "machine learning", "ethics in ai"]
    gaps = [t for t in priority if t in unexplored]

    # Add remaining
    remaining = list(unexplored - set(gaps))
    random.shuffle(remaining)
    gaps.extend(remaining)

    return gaps[:5]

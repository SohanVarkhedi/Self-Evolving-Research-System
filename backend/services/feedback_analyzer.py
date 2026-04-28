"""
EvoResearch Feedback Analyzer
Infers content quality from implicit user behavior signals.
NO explicit feedback required — uses engagement metrics.
"""
from sqlalchemy.orm import Session
from database import Interaction, Content


def compute_engagement_score(
    time_spent: float,
    clicks: int = 1,
    scroll_depth: float = 0.0,
    copy_event: int = 0,
    revisit_count: int = 0,
) -> float:
    """
    Compute engagement score from implicit signals.

    Formula:
        engagement = 0.35 * norm(time_spent)
                   + 0.25 * norm(clicks)
                   + 0.20 * norm(scroll_depth)
                   + 0.10 * norm(copy_events)
                   + 0.10 * norm(revisit_count)

    All values normalized to [0, 1].
    """
    # Normalize time: 0-300s maps to 0-1 (5 min cap)
    norm_time = min(time_spent / 300.0, 1.0) if time_spent > 0 else 0.0

    # Quick bounce penalty: < 5s = very low engagement
    if time_spent < 5.0:
        norm_time *= 0.2

    # Normalize clicks: 0-10 maps to 0-1
    norm_clicks = min(clicks / 10.0, 1.0)

    # Scroll depth is already 0-1
    norm_scroll = min(max(scroll_depth, 0.0), 1.0)

    # Copy events: 0-5 maps to 0-1
    norm_copy = min(copy_event / 5.0, 1.0)

    # Revisit: 0-5 maps to 0-1
    norm_revisit = min(revisit_count / 5.0, 1.0)

    score = (
        0.35 * norm_time
        + 0.25 * norm_clicks
        + 0.20 * norm_scroll
        + 0.10 * norm_copy
        + 0.10 * norm_revisit
    )

    return round(min(max(score, 0.0), 1.0), 4)


def classify_engagement(score: float) -> str:
    """Classify engagement into human-readable categories."""
    if score >= 0.75:
        return "highly_engaged"
    elif score >= 0.50:
        return "engaged"
    elif score >= 0.25:
        return "moderate"
    elif score >= 0.10:
        return "low"
    return "bounced"


def analyze_interaction_quality(interaction: Interaction) -> dict:
    """
    Analyze a single interaction for quality signals.
    Returns insights about the interaction.
    """
    score = compute_engagement_score(
        time_spent=interaction.time_spent,
        scroll_depth=interaction.scroll_depth,
        copy_event=interaction.copy_event,
    )

    classification = classify_engagement(score)

    insights = {
        "engagement_score": score,
        "classification": classification,
        "signals": {},
    }

    # Detailed signal analysis
    if interaction.time_spent < 5:
        insights["signals"]["quick_bounce"] = True
        insights["signals"]["likely_irrelevant"] = True
    elif interaction.time_spent > 120:
        insights["signals"]["deep_read"] = True
        insights["signals"]["likely_valuable"] = True

    if interaction.scroll_depth > 0.8:
        insights["signals"]["full_read"] = True
    elif interaction.scroll_depth < 0.2 and interaction.time_spent > 10:
        insights["signals"]["skimmed"] = True

    if interaction.copy_event > 0:
        insights["signals"]["content_saved"] = True
        insights["signals"]["actionable"] = True

    return insights


def update_content_quality(content_id: str, engagement_score: float, db: Session):
    """
    Update content quality score based on user engagement.
    Uses exponential moving average.
    """
    content = db.query(Content).filter(Content.id == content_id).first()
    if not content:
        return

    alpha = 0.2  # smoothing factor
    old_score = content.quality_score or 0.5
    new_score = alpha * engagement_score + (1 - alpha) * old_score
    content.quality_score = round(new_score, 4)
    db.commit()


def get_user_engagement_stats(user_id: str, db: Session) -> dict:
    """Compute aggregate engagement stats for a user."""
    interactions = (
        db.query(Interaction)
        .filter(Interaction.user_id == user_id)
        .all()
    )

    if not interactions:
        return {
            "total_interactions": 0,
            "avg_engagement": 0.0,
            "avg_time_spent": 0.0,
            "engagement_distribution": {},
        }

    scores = [i.engagement_score for i in interactions]
    times = [i.time_spent for i in interactions]

    # Distribution
    dist = {"highly_engaged": 0, "engaged": 0, "moderate": 0, "low": 0, "bounced": 0}
    for s in scores:
        cat = classify_engagement(s)
        dist[cat] += 1

    return {
        "total_interactions": len(interactions),
        "avg_engagement": round(sum(scores) / len(scores), 4),
        "avg_time_spent": round(sum(times) / len(times), 2),
        "engagement_distribution": dist,
    }

"""
EvoResearch Analytics Router
/analytics — User analytics and insights dashboard data.
"""
from collections import defaultdict
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db, User, Interaction
from auth import get_current_user
from models.schemas import AnalyticsResponse
from services.feedback_analyzer import get_user_engagement_stats
from services.query_processor import extract_topics

router = APIRouter(tags=["Analytics"])


@router.get("/analytics", response_model=AnalyticsResponse)
async def analytics(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get comprehensive analytics for the current user.
    Returns: top interests, engagement trends, activity heatmap, learning trends.
    """
    interactions = (
        db.query(Interaction)
        .filter(Interaction.user_id == user.id)
        .order_by(Interaction.timestamp.desc())
        .all()
    )

    # ── Top Interests ────────────────────────────────────────
    topic_counts = defaultdict(int)
    topic_engagement = defaultdict(float)
    for inter in interactions:
        topics = extract_topics(inter.query)
        for t in topics:
            topic_counts[t] += 1
            topic_engagement[t] += inter.engagement_score

    top_interests = []
    for topic in sorted(topic_counts, key=topic_counts.get, reverse=True)[:8]:
        avg_eng = topic_engagement[topic] / max(topic_counts[topic], 1)
        top_interests.append({
            "topic": topic,
            "count": topic_counts[topic],
            "avg_engagement": round(avg_eng, 3),
        })

    # ── Engagement Trend (last 14 days) ──────────────────────
    now = datetime.now(timezone.utc)
    engagement_trend = []
    for days_ago in range(13, -1, -1):
        day = now - timedelta(days=days_ago)
        day_start = day.replace(hour=0, minute=0, second=0, microsecond=0)
        day_end = day_start + timedelta(days=1)

        day_interactions = [
            i for i in interactions
            if i.timestamp and day_start <= i.timestamp.replace(tzinfo=timezone.utc) < day_end
        ]

        avg_eng = 0.0
        count = len(day_interactions)
        if count > 0:
            avg_eng = sum(i.engagement_score for i in day_interactions) / count

        engagement_trend.append({
            "date": day_start.strftime("%Y-%m-%d"),
            "avg_engagement": round(avg_eng, 3),
            "query_count": count,
        })

    # ── Activity Heatmap (hour of day × day of week) ─────────
    heatmap = defaultdict(int)
    for inter in interactions:
        if inter.timestamp:
            ts = inter.timestamp
            hour = ts.hour
            dow = ts.strftime("%a")
            heatmap[f"{dow}-{hour}"] += 1

    activity_heatmap = [
        {"day": key.split("-")[0], "hour": int(key.split("-")[1]), "count": count}
        for key, count in heatmap.items()
    ]

    # ── Learning Trends (topics over time) ───────────────────
    # Group by week
    weekly_topics = defaultdict(lambda: defaultdict(int))
    for inter in interactions:
        if inter.timestamp:
            week = inter.timestamp.strftime("%Y-W%W")
            topics = extract_topics(inter.query)
            for t in topics:
                weekly_topics[week][t] += 1

    learning_trends = []
    for week in sorted(weekly_topics.keys()):
        top = sorted(weekly_topics[week].items(), key=lambda x: -x[1])[:3]
        learning_trends.append({
            "week": week,
            "topics": [{"topic": t, "count": c} for t, c in top],
        })

    # ── Aggregates ───────────────────────────────────────────
    stats = get_user_engagement_stats(user.id, db)

    return AnalyticsResponse(
        top_interests=top_interests,
        engagement_trend=engagement_trend,
        activity_heatmap=activity_heatmap,
        learning_trends=learning_trends[-8:],  # last 8 weeks
        total_queries=stats["total_interactions"],
        avg_engagement=stats["avg_engagement"],
        total_time_spent=stats["avg_time_spent"] * stats["total_interactions"],
    )

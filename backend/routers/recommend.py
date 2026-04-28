"""
EvoResearch Recommend Router
/recommend — Personalized topic recommendations.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db, User, RecommendationLog
from auth import get_current_user
from models.schemas import RecommendationResponse, TopicSuggestion
from services.recommendation import get_recommendations
from services.research_path import get_research_graph, predict_next_topic, get_learning_path

router = APIRouter(tags=["Recommendations"])


@router.get("/recommend", response_model=RecommendationResponse)
async def recommend(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get personalized recommendations:
    - Next topics to explore
    - Related concepts
    - Knowledge gaps
    """
    recs = get_recommendations(user, db)

    # Build response
    next_topics = [
        TopicSuggestion(
            topic=r["topic"],
            reason=r["reason"],
            score=r["score"],
        )
        for r in recs.get("next_topics", [])
    ]

    related = recs.get("related_concepts", [])
    gaps = recs.get("knowledge_gaps", [])

    # Log recommendations
    log = RecommendationLog(
        user_id=user.id,
        recommended_topics=[r["topic"] for r in recs.get("next_topics", [])],
    )
    db.add(log)
    db.commit()

    return RecommendationResponse(
        next_topics=next_topics,
        related_concepts=related,
        knowledge_gaps=gaps,
    )


@router.get("/research-path")
async def research_path(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Get the user's research path graph for visualization."""
    graph = get_research_graph(user, db)
    learning_path = get_learning_path(user, db)

    return {
        "graph": graph,
        "learning_path": learning_path,
    }

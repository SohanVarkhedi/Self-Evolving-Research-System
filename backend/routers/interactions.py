"""
EvoResearch Interactions Router
/track-interaction — Records user behavior signals.
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from database import get_db, User, Interaction
from auth import get_current_user
from models.schemas import TrackInteractionRequest, TrackInteractionResponse

from services.feedback_analyzer import compute_engagement_score
from services.personalization import update_topic_weights
from services.query_processor import extract_topics

router = APIRouter(tags=["Interactions"])


@router.post("/track-interaction", response_model=TrackInteractionResponse)
async def track_interaction(
    req: TrackInteractionRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Track user interaction behavior.
    Computes engagement score from implicit signals and updates user profile.
    """
    # Compute engagement score
    # Check revisit count for this query
    revisit_count = 0
    if req.query:
        revisit_count = (
            db.query(func.count(Interaction.id))
            .filter(
                Interaction.user_id == user.id,
                Interaction.query == req.query,
            )
            .scalar()
            or 0
        )

    engagement = compute_engagement_score(
        time_spent=req.time_spent,
        clicks=1 if req.clicked_result else 0,
        scroll_depth=req.scroll_depth,
        copy_event=req.copy_event,
        revisit_count=revisit_count,
    )

    # Find the most recent interaction for this query to update
    existing = (
        db.query(Interaction)
        .filter(
            Interaction.user_id == user.id,
            Interaction.query == req.query,
        )
        .order_by(Interaction.timestamp.desc())
        .first()
    )

    if existing:
        # Update existing interaction with behavior data
        existing.time_spent = req.time_spent
        existing.scroll_depth = req.scroll_depth
        existing.copy_event = req.copy_event
        existing.engagement_score = engagement
        if req.clicked_result:
            existing.clicked_result = req.clicked_result
        if req.session_id:
            existing.session_id = req.session_id
    else:
        # Create new interaction record
        interaction = Interaction(
            user_id=user.id,
            query=req.query or "(page view)",
            clicked_result=req.clicked_result,
            time_spent=req.time_spent,
            scroll_depth=req.scroll_depth,
            copy_event=req.copy_event,
            engagement_score=engagement,
            session_id=req.session_id,
        )
        db.add(interaction)

    db.commit()

    # Update topic weights based on engagement
    if req.query:
        topics = extract_topics(req.query)
        update_topic_weights(user, topics, engagement, db)

    return TrackInteractionResponse(
        status="ok",
        engagement_score=engagement,
    )

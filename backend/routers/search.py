"""
EvoResearch Search Router
/search — Main intelligent query endpoint.
"""
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db, User, Interaction, Content
from auth import get_current_user
from models.schemas import SearchRequest, SearchResponse, SourceDocument

from services.query_processor import process_query
from services.retrieval_engine import search as vector_search
from services.llm_service import generate_response
from services.adaptive_prompt import build_adaptive_prompt
from services.ensemble import ensemble_evaluate
from services.memory_manager import add_to_session, get_session_context
from services.personalization import update_topic_weights
from services.research_path import record_transition
from services.recommendation import get_recommendations

router = APIRouter(tags=["Search"])


@router.post("/search", response_model=SearchResponse)
async def search(
    req: SearchRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Main search endpoint. Orchestrates:
    1. Query processing (intent, topics, complexity)
    2. RAG retrieval (vector search)
    3. Adaptive prompt building
    4. LLM generation
    5. Ensemble evaluation
    6. Memory update
    7. Research path tracking
    """
    session_id = req.session_id or str(uuid.uuid4())

    # ── 1. Process Query ─────────────────────────────────────
    query_info = process_query(req.query, req.mode, user.user_level)

    # ── 2. RAG Retrieval ─────────────────────────────────────
    retrieved_docs = vector_search(req.query)

    # ── 3. Build Adaptive Prompt ─────────────────────────────
    prompt = build_adaptive_prompt(
        query=req.query,
        intent=query_info["intent"],
        topics=query_info["topics"],
        user_level=query_info["complexity"],
        user_preferences=user.preferences,
        session_id=session_id,
        user=user,
        db=db,
        context_docs=retrieved_docs,
    )

    # ── 4. LLM Generation ───────────────────────────────────
    llm_result = generate_response(
        query=req.query,
        intent=query_info["intent"],
        topics=query_info["topics"],
        context_docs=retrieved_docs,
        user_level=query_info["complexity"],
        prompt_template=prompt,
    )

    # ── 5. Ensemble Evaluation ───────────────────────────────
    retrieval_scores = [d.get("relevance_score", 0) for d in retrieved_docs]
    topic_match = any(
        t.lower() in llm_result["answer"].lower()
        for t in query_info["topics"]
        if t != "general"
    )

    eval_result = ensemble_evaluate(
        query_topics=query_info["topics"],
        response_text=llm_result["answer"],
        retrieval_scores=retrieval_scores,
        topic_match=topic_match,
    )

    # ── 6. Memory Update ────────────────────────────────────
    # Get previous session topics for path tracking
    prev_context = get_session_context(session_id, last_n=1)
    prev_topics = []
    if prev_context:
        prev_topics = prev_context[-1].get("topics", [])

    add_to_session(session_id, {
        "query": req.query,
        "intent": query_info["intent"],
        "topics": query_info["topics"],
        "response_summary": llm_result["answer"][:200],
    })

    # ── 7. Research Path Tracking ────────────────────────────
    if prev_topics and prev_topics != ["general"]:
        record_transition(user, prev_topics, query_info["topics"], db)

    # ── 8. Record Interaction ────────────────────────────────
    interaction = Interaction(
        user_id=user.id,
        query=req.query,
        query_intent=query_info["intent"],
        response_summary=llm_result["answer"][:500],
        session_id=session_id,
    )
    db.add(interaction)
    db.commit()

    # Update topic weights (light engagement assumed from searching)
    update_topic_weights(user, query_info["topics"], 0.5, db)

    # ── 9. Get Quick Recommendations ─────────────────────────
    recs = get_recommendations(user, db)
    rec_topics = [r["topic"] for r in recs.get("next_topics", [])[:3]]

    # ── Build Response ───────────────────────────────────────
    sources = [
        SourceDocument(
            id=d.get("id", ""),
            title=d.get("title", ""),
            snippet=d.get("snippet", ""),
            relevance_score=d.get("relevance_score", 0),
            source=d.get("source", ""),
        )
        for d in retrieved_docs[:5]
    ]

    return SearchResponse(
        query=req.query,
        intent=query_info["intent"],
        answer=llm_result["answer"],
        sources=sources,
        confidence_score=eval_result["confidence_score"],
        relevance_score=eval_result["relevance_score"],
        quality_grade=eval_result["quality_grade"],
        recommended_topics=rec_topics,
        session_id=session_id,
    )

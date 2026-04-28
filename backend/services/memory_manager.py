"""
EvoResearch Memory Manager
Implements short-term (session) and long-term (persistent) memory.
"""
from collections import defaultdict
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session
from database import User, Interaction


# ── Short-Term Memory (Session-Based) ────────────────────────
# In-memory store: session_id → list of context entries
_session_memory: dict[str, list[dict]] = defaultdict(list)
MAX_SESSION_CONTEXT = 20  # max items per session


def add_to_session(session_id: str, entry: dict):
    """Add an entry to session memory."""
    if not session_id:
        return
    mem = _session_memory[session_id]
    mem.append({
        **entry,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    })
    # Trim to max
    if len(mem) > MAX_SESSION_CONTEXT:
        _session_memory[session_id] = mem[-MAX_SESSION_CONTEXT:]


def get_session_context(session_id: str, last_n: int = 5) -> list[dict]:
    """Retrieve recent session context."""
    if not session_id:
        return []
    mem = _session_memory.get(session_id, [])
    return mem[-last_n:]


def clear_session(session_id: str):
    """Clear session memory."""
    _session_memory.pop(session_id, None)


def get_session_topics(session_id: str) -> list[str]:
    """Extract all topics discussed in the current session."""
    context = get_session_context(session_id, last_n=MAX_SESSION_CONTEXT)
    topics = set()
    for entry in context:
        for t in entry.get("topics", []):
            topics.add(t)
    return list(topics)


# ── Long-Term Memory (Persistent) ───────────────────────────

def get_long_term_context(user: User, db: Session, limit: int = 10) -> list[dict]:
    """
    Retrieve relevant long-term context from user's interaction history.
    Returns recent interactions formatted as context entries.
    """
    interactions = (
        db.query(Interaction)
        .filter(Interaction.user_id == user.id)
        .order_by(Interaction.timestamp.desc())
        .limit(limit)
        .all()
    )

    context = []
    for inter in interactions:
        context.append({
            "query": inter.query,
            "intent": inter.query_intent or "general",
            "response_summary": inter.response_summary or "",
            "engagement": inter.engagement_score,
            "timestamp": inter.timestamp.isoformat() if inter.timestamp else "",
        })

    return context


def build_memory_prompt(
    session_id: str,
    user: Optional[User] = None,
    db: Optional[Session] = None, 
) -> str:
    """
    Build a context string for the LLM from both short-term and long-term memory.
    """
    parts = []

    # Short-term context
    session_ctx = get_session_context(session_id, last_n=3)
    if session_ctx:
        parts.append("Recent conversation context:")
        for entry in session_ctx:
            q = entry.get("query", "")
            summary = entry.get("response_summary", "")
            if q:
                parts.append(f"  Q: {q}")
            if summary:
                parts.append(f"  A: {summary[:200]}")

    # Long-term context
    if user and db:
        lt_ctx = get_long_term_context(user, db, limit=5)
        if lt_ctx:
            parts.append("\nUser's past interests:")
            seen_queries = set()
            for entry in lt_ctx:
                q = entry.get("query", "")
                if q and q not in seen_queries:
                    seen_queries.add(q)
                    parts.append(f"  - {q}")

    return "\n".join(parts) if parts else ""


def get_all_sessions() -> list[str]:
    """Get all active session IDs."""
    return list(_session_memory.keys())

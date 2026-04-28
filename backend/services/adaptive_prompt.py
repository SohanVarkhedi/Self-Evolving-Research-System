"""
EvoResearch Adaptive Prompt Generator
Dynamically constructs LLM prompts based on user profile,
query intent, interaction history, and memory context.
"""
from services.memory_manager import build_memory_prompt
from typing import Optional
from sqlalchemy.orm import Session
from database import User


# ── Prompt Templates ─────────────────────────────────────────

LEVEL_INSTRUCTIONS = {
    "beginner": (
        "The user is a BEGINNER. Use simple, clear language. "
        "Avoid jargon or define it when used. Use analogies and examples. "
        "Break down complex concepts into small, digestible steps. "
        "Include practical exercises or questions to verify understanding."
    ),
    "intermediate": (
        "The user has INTERMEDIATE knowledge. Use standard technical language "
        "but explain advanced concepts when introduced. Provide both theoretical "
        "understanding and practical applications. Include code examples where relevant."
    ),
    "advanced": (
        "The user is ADVANCED. Use precise technical language freely. "
        "Focus on nuances, edge cases, and architectural considerations. "
        "Reference papers and advanced techniques. Compare approaches quantitatively. "
        "Discuss trade-offs, scalability, and production considerations."
    ),
}

INTENT_TEMPLATES = {
    "explain": (
        "Provide a thorough EXPLANATION of the topic. "
        "Structure your response with clear sections. "
        "Start with a concise definition, then go deeper."
    ),
    "summarize": (
        "Provide a concise SUMMARY. Use bullet points for key takeaways. "
        "Keep the response focused and scannable. "
        "Highlight the most important points first."
    ),
    "code": (
        "Provide a CODE IMPLEMENTATION. Include:"
        "\n- Clean, well-commented code"
        "\n- Type hints and docstrings"
        "\n- Usage examples"
        "\n- Brief explanation of design decisions"
    ),
    "structured": (
        "Provide a STRUCTURED comparison or analysis. "
        "Use tables, lists, and organized sections. "
        "Include pros/cons where relevant. "
        "Make the information easy to scan and reference."
    ),
}

FORMAT_PREFERENCES = {
    "detailed": "Be thorough and comprehensive. Include examples and edge cases.",
    "concise": "Be brief and to the point. Focus on the essential information only.",
    "visual": "Use tables, diagrams (in text), and structured formatting extensively.",
    "practical": "Focus on practical, actionable information. Include code and step-by-step guides.",
}


def build_adaptive_prompt(
    query: str,
    intent: str,
    topics: list[str],
    user_level: str = "intermediate",
    user_preferences: dict = None,
    session_id: str = "",
    user: Optional[User] = None,
    db: Optional[Session] = None,
    context_docs: list[dict] = None,
) -> str:
    """
    Build a fully adaptive prompt for the LLM.

    Adapts based on:
    - User expertise level
    - Query intent
    - Past interaction patterns
    - Session context (memory)
    - Retrieved documents
    """
    parts = []

    # System role
    parts.append("You are EvoResearch, an expert AI research assistant.")
    parts.append("You adapt your responses to each user's level and preferences.")
    parts.append("")

    # User level instructions
    level_instr = LEVEL_INSTRUCTIONS.get(user_level, LEVEL_INSTRUCTIONS["intermediate"])
    parts.append(f"## User Level\n{level_instr}")
    parts.append("")

    # Intent-specific instructions
    intent_instr = INTENT_TEMPLATES.get(intent, INTENT_TEMPLATES["explain"])
    parts.append(f"## Response Style\n{intent_instr}")
    parts.append("")

    # Format preferences
    if user_preferences:
        fmt = user_preferences.get("format", "")
        if fmt in FORMAT_PREFERENCES:
            parts.append(f"## Format Preference\n{FORMAT_PREFERENCES[fmt]}")
            parts.append("")

    # Topic context
    if topics and topics != ["general"]:
        parts.append(f"## Topic Focus\nThe query relates to: {', '.join(topics)}")
        parts.append("")

    # Retrieved documents context
    if context_docs:
        parts.append("## Retrieved Context")
        parts.append("Use the following relevant documents to ground your response:")
        for i, doc in enumerate(context_docs[:5], 1):
            title = doc.get("title", "")
            snippet = doc.get("snippet", "")
            parts.append(f"{i}. **{title}**: {snippet[:200]}")
        parts.append("")

    # Memory context
    memory_ctx = build_memory_prompt(session_id, user, db)
    if memory_ctx:
        parts.append(f"## Conversation Context\n{memory_ctx}")
        parts.append("")

    # Output formatting
    parts.append("## Output Format")
    parts.append("- Use Markdown formatting")
    parts.append("- Include section headers for long responses")
    parts.append("- Use code blocks with language tags for code")
    parts.append("- Be accurate and cite sources when possible")

    return "\n".join(parts)

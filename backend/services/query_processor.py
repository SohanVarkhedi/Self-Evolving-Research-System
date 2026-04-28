"""
EvoResearch Query Processor
Classifies query intent, extracts topics, determines complexity.
"""
import re
from typing import Tuple

# Topic keyword mappings for entity extraction
TOPIC_KEYWORDS = {
    "machine learning": ["machine learning", "ml", "supervised", "unsupervised", "classification", "regression"],
    "deep learning": ["deep learning", "neural network", "cnn", "rnn", "lstm", "transformer", "attention"],
    "natural language processing": ["nlp", "natural language", "text processing", "tokenization", "sentiment", "ner"],
    "computer vision": ["computer vision", "image recognition", "object detection", "segmentation", "yolo"],
    "reinforcement learning": ["reinforcement learning", "rl", "q-learning", "policy gradient", "reward"],
    "generative ai": ["generative ai", "gpt", "llm", "large language model", "diffusion", "gan", "vae"],
    "data science": ["data science", "pandas", "numpy", "data analysis", "visualization", "statistics"],
    "python": ["python", "pip", "virtualenv", "decorator", "generator"],
    "mathematics": ["linear algebra", "calculus", "probability", "statistics", "optimization", "gradient"],
    "databases": ["sql", "database", "postgresql", "mongodb", "redis", "query optimization"],
    "cloud computing": ["aws", "azure", "gcp", "cloud", "kubernetes", "docker", "serverless"],
    "ethics in ai": ["ai ethics", "bias", "fairness", "explainability", "interpretability", "responsible ai"],
    "robotics": ["robotics", "ros", "kinematics", "autonomous", "sensor fusion"],
    "web development": ["react", "javascript", "html", "css", "api", "rest", "graphql", "frontend", "backend"],
}

# Intent classification patterns
INTENT_PATTERNS = {
    "explain": [r"\bexplain\b", r"\bwhat is\b", r"\bwhat are\b", r"\bhow does\b", r"\bwhy\b", r"\bdescribe\b", r"\bdefine\b"],
    "summarize": [r"\bsummarize\b", r"\bsummary\b", r"\btldr\b", r"\bbrief\b", r"\boverview\b", r"\bquick\b"],
    "code": [r"\bcode\b", r"\bimplement\b", r"\bwrite a\b", r"\bprogram\b", r"\bfunction\b", r"\bscript\b", r"\bexample code\b"],
    "structured": [r"\bcompare\b", r"\blist\b", r"\bsteps\b", r"\bpros and cons\b", r"\btable\b", r"\bdifference\b"],
}

COMPLEXITY_INDICATORS = {
    "beginner": [r"\bbasic\b", r"\bsimple\b", r"\bbeginner\b", r"\bintro\b", r"\beasy\b", r"\bfundamental\b"],
    "advanced": [r"\badvanced\b", r"\bin-depth\b", r"\bdetailed\b", r"\bcomplex\b", r"\barchitecture\b", r"\boptimiz\b"],
}


def classify_intent(query: str, mode: str = "auto") -> str:
    """Classify the query intent: explain, summarize, code, structured, or general."""
    if mode != "auto":
        return mode

    q = query.lower()
    scores = {}
    for intent, patterns in INTENT_PATTERNS.items():
        score = sum(1 for p in patterns if re.search(p, q))
        if score > 0:
            scores[intent] = score

    if scores:
        return max(scores, key=scores.get)
    return "explain"  # default


def extract_topics(query: str) -> list[str]:
    """Extract topic entities from query text."""
    q = query.lower()
    found = []
    for topic, keywords in TOPIC_KEYWORDS.items():
        for kw in keywords:
            if kw in q:
                found.append(topic)
                break
    return found if found else ["general"]


def determine_complexity(query: str, user_level: str = "intermediate") -> str:
    """Determine the complexity level of the response needed."""
    q = query.lower()
    for level, patterns in COMPLEXITY_INDICATORS.items():
        for p in patterns:
            if re.search(p, q):
                return level
    return user_level


def process_query(query: str, mode: str = "auto", user_level: str = "intermediate") -> dict:
    """
    Full query processing pipeline.
    Returns: {intent, topics, complexity, sanitized_query}
    """
    # Sanitize
    sanitized = query.strip()
    sanitized = re.sub(r'[<>{}]', '', sanitized)  # basic XSS protection

    intent = classify_intent(sanitized, mode)
    topics = extract_topics(sanitized)
    complexity = determine_complexity(sanitized, user_level)

    return {
        "intent": intent,
        "topics": topics,
        "complexity": complexity,
        "sanitized_query": sanitized,
    }

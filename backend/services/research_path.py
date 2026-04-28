"""
EvoResearch Research Path Builder
Tracks user research journeys as a directed graph.
Nodes = topics, Edges = transitions between topics.
"""
from collections import defaultdict
from sqlalchemy.orm import Session
from database import User, TopicGraphEdge, Interaction
from services.query_processor import extract_topics


def record_transition(
    user: User,
    from_topics: list[str],
    to_topics: list[str],
    db: Session,
):
    """Record topic transitions in the graph."""
    for src in from_topics:
        for tgt in to_topics:
            if src == tgt:
                continue

            # Check if edge exists
            existing = (
                db.query(TopicGraphEdge)
                .filter(
                    TopicGraphEdge.user_id == user.id,
                    TopicGraphEdge.source_topic == src,
                    TopicGraphEdge.target_topic == tgt,
                )
                .first()
            )

            if existing:
                existing.weight += 1.0
            else:
                edge = TopicGraphEdge(
                    source_topic=src,
                    target_topic=tgt,
                    user_id=user.id,
                    weight=1.0,
                )
                db.add(edge)

    db.commit()


def get_research_graph(user: User, db: Session) -> dict:
    """
    Build the complete research path graph for a user.
    Returns: {nodes: [...], edges: [...]}
    """
    edges = (
        db.query(TopicGraphEdge)
        .filter(TopicGraphEdge.user_id == user.id)
        .all()
    )

    # Collect unique nodes
    node_set = set()
    edge_list = []
    for e in edges:
        node_set.add(e.source_topic)
        node_set.add(e.target_topic)
        edge_list.append({
            "source": e.source_topic,
            "target": e.target_topic,
            "weight": e.weight,
        })

    # Compute node sizes based on interaction frequency
    topic_counts = defaultdict(int)
    interactions = (
        db.query(Interaction)
        .filter(Interaction.user_id == user.id)
        .all()
    )
    for inter in interactions:
        topics = extract_topics(inter.query)
        for t in topics:
            topic_counts[t] += 1
            node_set.add(t)

    nodes = []
    for topic in node_set:
        count = topic_counts.get(topic, 0)
        nodes.append({
            "id": topic,
            "label": topic.title(),
            "size": min(10 + count * 3, 50),  # scale node size
            "count": count,
        })

    return {"nodes": nodes, "edges": edge_list}


def predict_next_topic(user: User, current_topics: list[str], db: Session) -> list[dict]:
    """
    Predict the next best topic based on transition probabilities.
    Uses Markov-chain-like approach from the research path graph.
    """
    if not current_topics:
        return []

    # Get outgoing edges from current topics
    candidates = defaultdict(float)
    for topic in current_topics:
        edges = (
            db.query(TopicGraphEdge)
            .filter(
                TopicGraphEdge.user_id == user.id,
                TopicGraphEdge.source_topic == topic,
            )
            .all()
        )

        total_weight = sum(e.weight for e in edges) or 1.0
        for e in edges:
            # Transition probability
            prob = e.weight / total_weight
            candidates[e.target_topic] += prob

    # Sort by probability
    predictions = [
        {"topic": t, "probability": round(p, 3)}
        for t, p in sorted(candidates.items(), key=lambda x: -x[1])
    ]

    return predictions[:5]


def get_learning_path(user: User, db: Session) -> list[str]:
    """
    Suggest an optimized learning path based on the graph structure.
    Uses topological-sort-like ordering of topics.
    """
    graph = get_research_graph(user, db)

    if not graph["nodes"]:
        return ["machine learning", "deep learning", "natural language processing",
                "generative ai", "data science"]

    # Simple: order by most explored → least explored
    nodes_sorted = sorted(graph["nodes"], key=lambda n: -n["count"])
    # Suggest going from explored to unexplored
    path = [n["id"] for n in nodes_sorted]

    return path[:8]

"""
EvoResearch Database Layer
SQLite + SQLAlchemy ORM with all table definitions.
"""
import json
import uuid
from datetime import datetime, timezone

from sqlalchemy import (
    Column, String, Text, Float, Integer, JSON, DateTime, ForeignKey,
    create_engine, event
)
from sqlalchemy.orm import sessionmaker, declarative_base, relationship

from config import DATABASE_URL

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
    echo=False,
)

# Enable WAL mode for better concurrent reads
@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, connection_record):
    if "sqlite" in DATABASE_URL:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    """FastAPI dependency for DB sessions."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def generate_uuid() -> str:
    return str(uuid.uuid4())


# ── ORM Models ──────────────────────────────────────────────

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=generate_uuid)
    username = Column(String(100), unique=True, nullable=False, index=True)
    password_hash = Column(String(256), nullable=False)
    preferences = Column(JSON, default=dict)
    topic_weights = Column(JSON, default=dict)
    user_level = Column(String(20), default="intermediate")  # beginner / intermediate / advanced
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    interactions = relationship("Interaction", back_populates="user", cascade="all, delete-orphan")
    topic_edges = relationship("TopicGraphEdge", back_populates="user", cascade="all, delete-orphan")
    recommendation_logs = relationship("RecommendationLog", back_populates="user", cascade="all, delete-orphan")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    query = Column(Text, nullable=False)
    query_intent = Column(String(50), default="general")
    response_summary = Column(Text, default="")
    clicked_result = Column(Text, default="")
    time_spent = Column(Float, default=0.0)
    scroll_depth = Column(Float, default=0.0)
    copy_event = Column(Integer, default=0)
    engagement_score = Column(Float, default=0.0)
    session_id = Column(String, default="")
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc), index=True)

    user = relationship("User", back_populates="interactions")


class Content(Base):
    __tablename__ = "content"

    id = Column(String, primary_key=True, default=generate_uuid)
    title = Column(String(500), nullable=False)
    body = Column(Text, default="")
    source = Column(String(500), default="")
    content_type = Column(String(50), default="article")  # article / note / result
    topics = Column(JSON, default=list)
    quality_score = Column(Float, default=0.5)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class TopicGraphEdge(Base):
    __tablename__ = "topic_graph"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_topic = Column(String(200), nullable=False, index=True)
    target_topic = Column(String(200), nullable=False, index=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    weight = Column(Float, default=1.0)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="topic_edges")


class RecommendationLog(Base):
    __tablename__ = "recommendation_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(String, ForeignKey("users.id"), nullable=False, index=True)
    recommended_topics = Column(JSON, default=list)
    accepted_topic = Column(String(200), default="")
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    user = relationship("User", back_populates="recommendation_logs")


def init_db():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)

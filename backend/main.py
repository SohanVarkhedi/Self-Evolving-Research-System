"""
EvoResearch — Main FastAPI Application
Self-Evolving AI Research Copilot
"""
import sys
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from config import CORS_ORIGINS
from database import init_db

# Ensure backend is on the path
sys.path.insert(0, os.path.dirname(__file__))


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup/shutdown lifecycle."""
    # ── Startup ──────────────────────────────────────────────
    print("[+] EvoResearch starting up...")

    # 1. Initialize database
    init_db()
    print("  [OK] Database initialized")

    # 2. Seed data if empty
    from seed_data import seed_if_empty
    seed_if_empty()
    print("  [OK] Seed data loaded")

    # 3. Build/load FAISS index
    from services.retrieval_engine import load_index, build_index
    if not load_index():
        from seed_data import get_sample_documents
        docs = get_sample_documents()
        build_index(docs)
        print(f"  [OK] FAISS index built with {len(docs)} documents")
    else:
        from services.retrieval_engine import get_index_size
        print(f"  [OK] FAISS index loaded ({get_index_size()} documents)")

    print("[READY] EvoResearch ready!")

    yield

    # ── Shutdown ─────────────────────────────────────────────
    print("[STOP] EvoResearch shutting down...")


# ── Create App ───────────────────────────────────────────────

app = FastAPI(
    title="EvoResearch API",
    description="Self-Evolving AI Research Copilot — Adaptive, personalized research assistant",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS ─────────────────────────────────────────────────────

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # permissive for dev; tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Mount Routers ────────────────────────────────────────────

from routers.search import router as search_router
from routers.interactions import router as interactions_router
from routers.recommend import router as recommend_router
from routers.profile import router as profile_router
from routers.analytics import router as analytics_router

app.include_router(search_router, prefix="/api")
app.include_router(interactions_router, prefix="/api")
app.include_router(recommend_router, prefix="/api")
app.include_router(profile_router, prefix="/api")
app.include_router(analytics_router, prefix="/api")


# ── Health Check ─────────────────────────────────────────────

@app.get("/api/health")
async def health():
    from services.retrieval_engine import get_index_size
    return {
        "status": "ok",
        "service": "EvoResearch",
        "version": "1.0.0",
        "index_size": get_index_size(),
    }


# ── Root Redirect ────────────────────────────────────────────

@app.get("/")
async def root():
    return {
        "message": "EvoResearch API",
        "docs": "/docs",
        "health": "/api/health",
    }

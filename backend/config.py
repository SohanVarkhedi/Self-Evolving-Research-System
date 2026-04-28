"""
EvoResearch Configuration
Centralized settings management via environment variables.
"""
import os
from pathlib import Path

# Base paths
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

# Database
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATA_DIR / 'evoresearch.db'}")

# Security
SECRET_KEY = os.getenv("SECRET_KEY", "evoresearch-dev-secret-key-change-in-production")
AUTH_ENABLED = os.getenv("AUTH_ENABLED", "true").lower() == "true"

# AI / LLM
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4o-mini")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
DEMO_MODE = os.getenv("DEMO_MODE", "true").lower() == "true"

# RAG
FAISS_INDEX_PATH = str(DATA_DIR / "faiss_index.bin")
FAISS_TOP_K = int(os.getenv("FAISS_TOP_K", "5"))
SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.3"))

# Server
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5500,http://127.0.0.1:5500,http://localhost:8080").split(",")

# EvoResearch: A Self-Evolving AI Research Copilot

> An AI-powered research assistant that learns from your behavior, adapts to your style, and evolves over time — **without retraining the base LLM**.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔍 **Intelligent Query System** | Natural language search with intent classification (explain, summarize, code, structured) |
| 📚 **RAG Pipeline** | FAISS vector search over 20+ research articles with relevance scoring |
| 👁️ **Behavior Tracking** | Tracks time spent, scroll depth, clicks, copy events — all implicit |
| 🎯 **Personalization Engine** | Dynamic user profiles with topic interest weights and content adaptation |
| 💡 **Recommendation Engine** | Next topics, related concepts, knowledge gap detection |
| 🧠 **Feedback Inference** | Engagement scoring from implicit signals (no explicit feedback needed) |
| ⚡ **Adaptive Responses** | Prompts adjust to user level (beginner/intermediate/advanced) |
| 🏆 **Multi-Model Ensemble** | Confidence scores, relevance scores, quality grades (A+ to D) |
| 💾 **Memory System** | Short-term (session) + long-term (persistent) memory |
| 🗺️ **Research Path Builder** | Graph visualization of your learning journey with path prediction |
| 📊 **Analytics Dashboard** | Engagement trends, interest charts, activity heatmap |

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│                    Frontend                      │
│  HTML/CSS/JS · Chart.js · Canvas Graph           │
│  Search │ Recommendations │ Analytics │ Profile  │
└─────────────────┬───────────────────────────────┘
                  │ REST API (Basic Auth)
┌─────────────────▼───────────────────────────────┐
│                FastAPI Backend                    │
│  ┌──────────────────────────────────────────┐    │
│  │           API Gateway (Routers)           │    │
│  │  /search  /recommend  /analytics          │    │
│  │  /track-interaction  /user-profile        │    │
│  └──────────────┬───────────────────────────┘    │
│  ┌──────────────▼───────────────────────────┐    │
│  │         Service Layer (Intelligence)      │    │
│  │  Query Processor    │  LLM Service        │    │
│  │  Retrieval Engine   │  Personalization     │    │
│  │  Recommendation     │  Feedback Analyzer   │    │
│  │  Memory Manager     │  Research Path       │    │
│  │  Ensemble           │  Adaptive Prompt     │    │
│  └──────────────┬───────────────────────────┘    │
│  ┌──────────────▼───────────────────────────┐    │
│  │            Data Layer                     │    │
│  │  SQLite (Users, Interactions, Content)    │    │
│  │  FAISS / NumPy (Vector Index)             │    │
│  │  In-Memory (Session Cache)                │    │
│  └──────────────────────────────────────────┘    │
└─────────────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- A modern web browser

### 1. Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

The server will:
- Initialize the SQLite database
- Seed 20 research articles + a demo user
- Build the FAISS vector index
- Start on http://localhost:8000

### 2. Frontend Setup

Simply open `frontend/index.html` in your browser, or serve it:

```bash
cd frontend
python -m http.server 5500
# Visit http://localhost:5500
```

### 3. Login

- **Username:** `demo`
- **Password:** `demo`

### Docker Setup (Optional)

```bash
docker-compose up --build
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
```

---

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/search` | Search with NLP query |
| POST | `/api/track-interaction` | Track user behavior |
| GET | `/api/recommend` | Get recommendations |
| GET | `/api/research-path` | Get research graph |
| GET | `/api/user-profile` | Get user profile |
| PUT | `/api/user-profile` | Update preferences |
| GET | `/api/analytics` | Get analytics data |
| POST | `/api/login` | Login |
| POST | `/api/register` | Register |
| GET | `/api/health` | Health check |

All endpoints use HTTP Basic Auth.

---

## 🧪 Running Tests

```bash
cd backend
pytest tests/ -v
```

---

## 📊 Database Schema

### Tables
- **users** — id, username, password_hash, preferences, topic_weights, user_level
- **interactions** — user_id, query, intent, time_spent, scroll_depth, engagement_score
- **content** — title, body, source, topics, quality_score
- **topic_graph** — source_topic → target_topic with weights
- **recommendation_logs** — recommended_topics, accepted_topic

---

## 🎨 Design

The UI is inspired by [najm.framer.website](https://najm.framer.website/) with:
- Deep black backgrounds (#050505)
- Luminous lime-green accents (#c8ff00)
- Inter typography with JetBrains Mono for code
- Glassmorphism cards with subtle borders
- Smooth micro-animations and transitions
- Responsive layout with mobile sidebar toggle

---

## 🔮 Future Improvements

1. **Real-time streaming** — SSE/WebSocket for streaming LLM responses
2. **PDF export** — Export research sessions as formatted PDFs
3. **Multi-user collaboration** — Share research paths and recommendations
4. **Plugin system** — Custom data sources and retrieval strategies
5. **Advanced RAG** — Hybrid search (BM25 + vector), re-ranking, query decomposition
6. **Embedding cache** — Redis-based semantic caching for repeated queries
7. **Mobile app** — React Native companion app
8. **Voice search** — Whisper integration for voice queries
9. **Citation manager** — Integrate with Zotero/Mendeley
10. **Fine-tuned models** — LoRA adapters for domain-specific responses

---

## 📜 License

MIT License — use freely for personal and commercial projects.

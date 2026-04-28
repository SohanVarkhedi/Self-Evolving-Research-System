"""
EvoResearch Retrieval Engine
FAISS-based vector search with sentence-transformer embeddings.
In demo mode, uses pre-computed mock embeddings.
"""
import json
import os
import numpy as np
from typing import Optional

from config import DEMO_MODE, FAISS_INDEX_PATH, FAISS_TOP_K, SIMILARITY_THRESHOLD, DATA_DIR

# Global state
_index = None
_metadata: list[dict] = []
_embedding_model = None
EMBEDDING_DIM = 384  # all-MiniLM-L6-v2 dimension


def _get_embedding_model():
    """Lazy-load the sentence transformer model."""
    global _embedding_model
    if _embedding_model is not None:
        return _embedding_model
    if DEMO_MODE:
        return None
    try:
        from sentence_transformers import SentenceTransformer
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
        return _embedding_model
    except ImportError:
        return None


def _demo_embed(texts: list[str]) -> np.ndarray:
    """
    Deterministic pseudo-embeddings for demo mode.
    Uses character-frequency hashing to create reproducible vectors.
    """
    vectors = []
    for text in texts:
        t = text.lower().strip()
        vec = np.zeros(EMBEDDING_DIM, dtype=np.float32)
        for i, ch in enumerate(t):
            idx = ord(ch) % EMBEDDING_DIM
            vec[idx] += 1.0 / (1 + i * 0.01)
        # Normalize
        norm = np.linalg.norm(vec)
        if norm > 0:
            vec = vec / norm
        vectors.append(vec)
    return np.array(vectors, dtype=np.float32)


def embed_texts(texts: list[str]) -> np.ndarray:
    """Embed a list of text strings into vectors."""
    model = _get_embedding_model()
    if model is not None:
        return model.encode(texts, normalize_embeddings=True).astype(np.float32)
    return _demo_embed(texts)


def build_index(documents: list[dict]):
    """
    Build a FAISS index from a list of documents.
    Each doc: {id, title, body, source, content_type, topics}
    """
    global _index, _metadata
    try:
        import faiss
    except ImportError:
        # Fallback: use numpy-based brute force search
        _build_numpy_index(documents)
        return

    texts = [f"{d['title']}. {d.get('body', '')}" for d in documents]
    embeddings = embed_texts(texts)

    _index = faiss.IndexFlatIP(EMBEDDING_DIM)  # Inner product (cosine sim since normalized)
    _index.add(embeddings)
    _metadata = documents

    # Persist index
    faiss.write_index(_index, FAISS_INDEX_PATH)
    meta_path = FAISS_INDEX_PATH + ".meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)


def _build_numpy_index(documents: list[dict]):
    """Fallback: numpy-based search when FAISS is unavailable."""
    global _index, _metadata
    texts = [f"{d['title']}. {d.get('body', '')}" for d in documents]
    embeddings = embed_texts(texts)
    _index = embeddings  # just store the matrix
    _metadata = documents

    # Persist
    np.save(FAISS_INDEX_PATH + ".npy", embeddings)
    meta_path = FAISS_INDEX_PATH + ".meta.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(documents, f, ensure_ascii=False, indent=2)


def load_index():
    """Load persisted FAISS index from disk."""
    global _index, _metadata

    meta_path = FAISS_INDEX_PATH + ".meta.json"
    if not os.path.exists(meta_path):
        return False

    with open(meta_path, "r", encoding="utf-8") as f:
        _metadata = json.load(f)

    try:
        import faiss
        if os.path.exists(FAISS_INDEX_PATH):
            _index = faiss.read_index(FAISS_INDEX_PATH)
            return True
    except ImportError:
        pass

    # Numpy fallback
    npy_path = FAISS_INDEX_PATH + ".npy"
    if os.path.exists(npy_path):
        _index = np.load(npy_path)
        return True

    return False


def search(query: str, top_k: int = None) -> list[dict]:
    """
    Search the index for documents relevant to the query.
    Returns: list of {id, title, snippet, relevance_score, source}
    """
    if _index is None or len(_metadata) == 0:
        return []

    top_k = top_k or FAISS_TOP_K
    query_vec = embed_texts([query])

    try:
        import faiss
        if isinstance(_index, faiss.Index):
            scores, indices = _index.search(query_vec, min(top_k, _index.ntotal))
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx < 0:
                    continue
                if score < SIMILARITY_THRESHOLD:
                    continue
                doc = _metadata[idx]
                results.append({
                    "id": doc.get("id", str(idx)),
                    "title": doc.get("title", ""),
                    "snippet": (doc.get("body", "") or "")[:300],
                    "relevance_score": round(float(score), 4),
                    "source": doc.get("source", ""),
                })
            return results
    except (ImportError, AttributeError):
        pass

    # Numpy fallback
    if isinstance(_index, np.ndarray):
        scores = np.dot(_index, query_vec.T).flatten()
        top_indices = np.argsort(scores)[::-1][:top_k]
        results = []
        for idx in top_indices:
            score = scores[idx]
            if score < SIMILARITY_THRESHOLD:
                continue
            doc = _metadata[idx]
            results.append({
                "id": doc.get("id", str(idx)),
                "title": doc.get("title", ""),
                "snippet": (doc.get("body", "") or "")[:300],
                "relevance_score": round(float(score), 4),
                "source": doc.get("source", ""),
            })
        return results

    return []


def get_index_size() -> int:
    """Return number of documents in the index."""
    return len(_metadata)

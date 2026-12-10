import faiss
import json
import numpy as np
from app.config import Config
from app.services.embedding_service import embed_query

_index = None
_metadata = None


def load_index():
    global _index, _metadata
    if _index is None:
        _index = faiss.read_index(Config.FAISS_INDEX_PATH)
        with open(Config.FAISS_METADATA_PATH, "r", encoding="utf-8") as f:
            _metadata = json.load(f)
    return _index, _metadata


def _retrieve_raw(query, top_k=None):
    top_k = top_k or Config.TOP_K_RESULTS
    index, metadata = load_index()

    q_vec = embed_query(query).astype("float32").reshape(1, -1)
    similarities, indices = index.search(q_vec, top_k)

    results = []
    for sim, idx in zip(similarities[0], indices[0]):
        if idx == -1:
            continue
        item = metadata[idx]
        results.append({
            "text": item["text"],
            "source": item["source"],
            "similarity": float(sim)
        })

    return results


def is_relevant(results):
    if not results:
        return False
    return results[0]["similarity"] >= Config.RELEVANCE_THRESHOLD


# ---- spell correction + dedupe wrapper ----
from app.services.spell_service import SpellCorrector, dedupe

_corrector = None


def retrieve(query, top_k=None):
    global _corrector
    if _corrector is None:
        _, metadata = load_index()
        _corrector = SpellCorrector(m["text"] for m in metadata)

    query = _corrector.correct(query)
    k = top_k or Config.TOP_K_RESULTS
    results = dedupe(_retrieve_raw(query, top_k=k * 3))
    return results[:k]

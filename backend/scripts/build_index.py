import os
import json
import faiss
import numpy as np
from app.services.embedding_service import embed_texts
from app.config import Config

CHUNKS_PATH = os.path.join("data", "chunks", "all_chunks.json")
BATCH_SIZE = 256


def main():
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        chunks = json.load(f)

    texts = [c["text"] for c in chunks]
    total = len(texts)
    print(f"Embedding {total} chunks in batches of {BATCH_SIZE}...")

    dim = None
    index = None

    for start in range(0, total, BATCH_SIZE):
        end = min(start + BATCH_SIZE, total)
        batch_texts = texts[start:end]
        batch_embeddings = embed_texts(batch_texts, batch_size=BATCH_SIZE).astype("float32")

        if index is None:
            dim = batch_embeddings.shape[1]
            index = faiss.IndexFlatIP(dim)

        index.add(batch_embeddings)

        if (start // BATCH_SIZE) % 20 == 0 or end == total:
            print(f"  Progress: {end}/{total} chunks embedded")

    os.makedirs(os.path.dirname(Config.FAISS_INDEX_PATH), exist_ok=True)
    faiss.write_index(index, Config.FAISS_INDEX_PATH)

    with open(Config.FAISS_METADATA_PATH, "w", encoding="utf-8") as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print(f"FAISS index built with {index.ntotal} vectors -> {Config.FAISS_INDEX_PATH}")


if __name__ == "__main__":
    main()

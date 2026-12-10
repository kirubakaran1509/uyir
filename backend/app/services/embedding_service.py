from sentence_transformers import SentenceTransformer
from app.config import Config

_model = None

def get_model():
    global _model
    if _model is None:
        _model = SentenceTransformer(Config.EMBEDDING_MODEL)
    return _model


def embed_texts(texts, batch_size=64, show_progress=False):
    model = get_model()
    return model.encode(
        texts,
        batch_size=batch_size,
        show_progress_bar=show_progress,
        convert_to_numpy=True,
        normalize_embeddings=True
    )


def embed_query(text):
    model = get_model()
    return model.encode([text], convert_to_numpy=True, normalize_embeddings=True)[0]

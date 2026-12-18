from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer

from .config import EMBED_MODEL

# bge models work best when *queries* get this prefix (passages get none).
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "


@lru_cache(maxsize=1)
def _model() -> SentenceTransformer:
    print(f"[embed] loading '{EMBED_MODEL}'...")
    return SentenceTransformer(EMBED_MODEL)


def embed_passages(texts: list[str]) -> np.ndarray:
    return _model().encode(
        texts, normalize_embeddings=True, batch_size=32, show_progress_bar=True
    )


def embed_query(query: str) -> np.ndarray:
    return _model().encode(QUERY_PREFIX + query, normalize_embeddings=True)
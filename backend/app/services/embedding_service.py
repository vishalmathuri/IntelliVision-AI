from functools import lru_cache

from app.core.config import settings


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load the embedding model once, on first use."""

    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(
        settings.embedding_model,
        device="cpu",
    )


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    if not texts:
        return []

    model = get_embedding_model()

    vectors = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=False,
    )

    embeddings = vectors.tolist()

    for embedding in embeddings:
        if len(embedding) != settings.embedding_dimension:
            raise ValueError(
                "Embedding dimension does not match the configured database vector."
            )

    return embeddings

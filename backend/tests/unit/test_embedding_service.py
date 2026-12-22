import numpy as np
import pytest

from app.services import embedding_service


class FakeEmbeddingModel:
    def encode(self, texts, **kwargs):
        return np.ones((len(texts), 384), dtype=float)


def test_generate_embeddings_returns_vectors(monkeypatch):
    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: FakeEmbeddingModel(),
    )

    embeddings = embedding_service.generate_embeddings(
        ["First document chunk", "Second document chunk"]
    )

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 384


def test_generate_embeddings_empty_input():
    assert embedding_service.generate_embeddings([]) == []


def test_embedding_dimension_mismatch_raises_error(monkeypatch):
    class InvalidModel:
        def encode(self, texts, **kwargs):
            return np.ones((len(texts), 10), dtype=float)

    monkeypatch.setattr(
        embedding_service,
        "get_embedding_model",
        lambda: InvalidModel(),
    )

    with pytest.raises(ValueError):
        embedding_service.generate_embeddings(["test"])

import pytest

from app.services.chunking_service import split_text


def test_empty_text_returns_empty_list():
    assert split_text("   ") == []


def test_short_text_returns_one_chunk():
    text = "This is a short document."

    assert split_text(text) == [text]


def test_long_text_creates_multiple_chunks():
    text = " ".join(["intelligence"] * 500)

    chunks = split_text(
        text,
        chunk_size=300,
        overlap=50,
    )

    assert len(chunks) > 1
    assert all(len(chunk) <= 300 for chunk in chunks)


def test_chunks_preserve_document_content():
    text = " ".join(f"word{i}" for i in range(100))

    chunks = split_text(
        text,
        chunk_size=100,
        overlap=20,
    )

    combined = " ".join(chunks)

    for word in text.split():
        assert word in combined


def test_invalid_chunk_size_raises_error():
    with pytest.raises(ValueError):
        split_text("some text", chunk_size=0)


def test_invalid_overlap_raises_error():
    with pytest.raises(ValueError):
        split_text("some text", chunk_size=100, overlap=100)

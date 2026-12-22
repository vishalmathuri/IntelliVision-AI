from app.core.config import settings


def split_text(
    text: str,
    chunk_size: int | None = None,
    overlap: int | None = None,
) -> list[str]:
    """Split text into overlapping chunks without splitting words."""

    chunk_size = settings.rag_chunk_size if chunk_size is None else chunk_size
    overlap = settings.rag_chunk_overlap if overlap is None else overlap

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be non-negative and smaller than chunk size.")

    cleaned = " ".join(text.split())

    if not cleaned:
        return []

    if len(cleaned) <= chunk_size:
        return [cleaned]

    chunks: list[str] = []
    start = 0

    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))

        if end < len(cleaned):
            boundary = cleaned.rfind(" ", start, end)

            # Avoid producing an extremely short chunk.
            if boundary > start + chunk_size // 2:
                end = boundary

        chunk = cleaned[start:end].strip()

        if chunk:
            chunks.append(chunk)

        if end >= len(cleaned):
            break

        next_start = max(start + 1, end - overlap)

        # Start at a word boundary.
        whitespace = cleaned.find(" ", next_start, end)

        if whitespace != -1:
            next_start = whitespace + 1

        start = next_start

    return chunks

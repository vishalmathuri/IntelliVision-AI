from uuid import UUID

from fastapi.concurrency import run_in_threadpool
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.document_analysis import DocumentAnalysis
from app.models.document_chunk import DocumentChunk
from app.services.chunking_service import split_text
from app.services.embedding_service import generate_embeddings
from app.services.llm_service import generate_answer


async def index_document(
    db: AsyncSession,
    document_id: UUID,
) -> int:
    """Create and persist embeddings for an analyzed document."""

    result = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
    )
    analysis = result.scalar_one_or_none()

    if analysis is None:
        raise LookupError("Document analysis not found. Process the document first.")

    chunks = split_text(analysis.extracted_text)

    if not chunks:
        raise ValueError("The document contains no text to index.")

    embeddings = await run_in_threadpool(generate_embeddings, chunks)

    if len(chunks) != len(embeddings):
        raise RuntimeError("Embedding generation returned an unexpected result.")

    try:
        # Re-indexing replaces previous chunks for this document.
        await db.execute(
            delete(DocumentChunk).where(DocumentChunk.document_id == document_id)
        )

        records = [
            DocumentChunk(
                document_id=document_id,
                chunk_index=index,
                content=chunk,
                embedding=embedding,
                chunk_metadata={
                    "character_count": len(chunk),
                },
            )
            for index, (chunk, embedding) in enumerate(
                zip(chunks, embeddings, strict=True)
            )
        ]

        db.add_all(records)
        await db.commit()

    except Exception:
        await db.rollback()
        raise

    return len(records)


async def retrieve_relevant_chunks(
    db: AsyncSession,
    document_id: UUID,
    question: str,
    top_k: int,
) -> list[dict]:
    """Find the most relevant chunks using cosine similarity."""

    query_embeddings = await run_in_threadpool(
        generate_embeddings,
        [question],
    )
    query_embedding = query_embeddings[0]

    distance = DocumentChunk.embedding.cosine_distance(query_embedding)

    statement = (
        select(DocumentChunk, distance.label("distance"))
        .where(DocumentChunk.document_id == document_id)
        .order_by(distance)
        .limit(top_k)
    )

    result = await db.execute(statement)

    sources = []

    for chunk, cosine_distance in result.all():
        sources.append(
            {
                "chunk_id": chunk.id,
                "chunk_index": chunk.chunk_index,
                "content": chunk.content,
                "similarity": max(
                    0.0,
                    min(1.0, 1.0 - float(cosine_distance)),
                ),
            }
        )

    return sources


async def ask_document(
    db: AsyncSession,
    document_id: UUID,
    question: str,
    top_k: int | None = None,
) -> dict:
    """Retrieve document context and generate a grounded answer."""

    indexed_result = await db.execute(
        select(DocumentChunk.id)
        .where(DocumentChunk.document_id == document_id)
        .limit(1)
    )

    if indexed_result.scalar_one_or_none() is None:
        raise LookupError(
            "Document has not been indexed. Index it before asking questions."
        )

    sources = await retrieve_relevant_chunks(
        db=db,
        document_id=document_id,
        question=question,
        top_k=top_k or settings.rag_top_k,
    )

    if not sources:
        raise LookupError("No relevant document content was found.")

    context_parts = []

    for index, source in enumerate(sources, start=1):
        context_parts.append(f"[Source {index}]\n{source['content']}")

    context = "\n\n".join(context_parts)

    answer = await generate_answer(
        question=question,
        context=context,
    )

    return {
        "answer": answer,
        "sources": sources,
    }

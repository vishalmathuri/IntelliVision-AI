from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.db.session import get_db
from app.schemas.rag import (
    DocumentIndexResponse,
    QuestionRequest,
    QuestionResponse,
    SourceChunk,
)
from app.services.rag_service import ask_document, index_document

router = APIRouter(
    prefix="/documents",
    tags=["Document RAG"],
)


@router.post(
    "/{document_id}/index",
    response_model=DocumentIndexResponse,
)
async def index_document_endpoint(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    try:
        count = await index_document(db, document_id)

        return DocumentIndexResponse(
            message="Document indexed successfully.",
            document_id=document_id,
            chunks_created=count,
            embedding_model=settings.embedding_model,
        )

    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document indexing failed.",
        ) from exc


@router.post(
    "/{document_id}/ask",
    response_model=QuestionResponse,
)
async def ask_document_endpoint(
    document_id: UUID,
    payload: QuestionRequest,
    db: AsyncSession = Depends(get_db),
):
    try:
        result = await ask_document(
            db=db,
            document_id=document_id,
            question=payload.question,
            top_k=payload.top_k,
        )

        return QuestionResponse(
            document_id=document_id,
            question=payload.question,
            answer=result["answer"],
            sources=[SourceChunk(**source) for source in result["sources"]],
        )

    except LookupError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except RuntimeError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document question answering failed.",
        ) from exc

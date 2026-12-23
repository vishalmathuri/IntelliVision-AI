"""Document classification API endpoints."""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.document_analysis import DocumentAnalysis
from app.schemas.classification import ClassificationRead
from app.services.classification_service import (
    persist_classification,
    predict_category,
)

router = APIRouter(
    prefix="/documents",
    tags=["Document Classification"],
)


@router.post(
    "/{document_id}/classify",
    response_model=ClassificationRead,
    status_code=status.HTTP_200_OK,
)
async def classify_document_endpoint(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> ClassificationRead:
    """Classify a previously processed document."""
    result = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
    )
    analysis = result.scalar_one_or_none()

    if analysis is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Document analysis not found. Process the document first.",
        )

    try:
        prediction = await run_in_threadpool(
            predict_category,
            analysis.extracted_text,
        )
        persisted = await persist_classification(
            db,
            document_id,
            prediction,
        )
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc

    return ClassificationRead.model_validate(persisted)

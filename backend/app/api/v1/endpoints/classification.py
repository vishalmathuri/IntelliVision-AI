from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.api.v1.endpoints.documents import require_document
from app.db.session import get_db
from app.models.document_analysis import DocumentAnalysis
from app.models.user import User
from app.schemas.classification import ClassificationRead
from app.services.classification_service import persist_classification, predict_category

router = APIRouter(prefix="/documents", tags=["Document Classification"])


@router.post(
    "/{document_id}/classify",
    response_model=ClassificationRead,
    status_code=status.HTTP_200_OK,
)
async def classify_document_endpoint(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ClassificationRead:
    await require_document(db, document_id, user)
    result = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
    )
    analysis = result.scalar_one_or_none()
    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Document analysis not found. Process the document first.",
        )
    try:
        prediction = await run_in_threadpool(predict_category, analysis.extracted_text)
        persisted = await persist_classification(db, document_id, prediction)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return ClassificationRead.model_validate(persisted)

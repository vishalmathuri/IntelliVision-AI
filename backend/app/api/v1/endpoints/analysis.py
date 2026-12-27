from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.api.v1.endpoints.documents import require_document
from app.db.session import get_db
from app.models.document_analysis import DocumentAnalysis
from app.models.user import User
from app.schemas.analysis import DocumentAnalysisRead, DocumentTextRead
from app.schemas.jobs import ProcessingJobRead
from app.services.analysis_service import get_document_analysis
from app.services.job_service import enqueue_document_job

router = APIRouter(prefix="/documents", tags=["Document Intelligence"])


def serialize_analysis(analysis: DocumentAnalysis) -> DocumentAnalysisRead:
    return DocumentAnalysisRead.model_validate(analysis)


@router.post(
    "/{document_id}/process",
    response_model=ProcessingJobRead,
    status_code=status.HTTP_202_ACCEPTED,
)
async def process_document_endpoint(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await require_document(db, document_id, user)
    job = await enqueue_document_job(db, document_id)
    await db.commit()
    await db.refresh(job)
    return job


@router.get("/{document_id}/analysis", response_model=DocumentAnalysisRead)
async def read_document_analysis(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await require_document(db, document_id, user)
    analysis = await get_document_analysis(db, document_id)
    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found. Wait for processing to complete.",
        )
    return serialize_analysis(analysis)


@router.get("/{document_id}/text", response_model=DocumentTextRead)
async def read_document_text(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    await require_document(db, document_id, user)
    analysis = await get_document_analysis(db, document_id)
    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Extracted text not found. Wait for processing to complete.",
        )
    return DocumentTextRead(
        document_id=document_id,
        extracted_text=analysis.extracted_text,
        character_count=analysis.character_count,
        word_count=analysis.word_count,
    )

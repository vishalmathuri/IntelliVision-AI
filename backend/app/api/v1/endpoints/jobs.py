from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.processing_job import ProcessingJob
from app.models.user import User
from app.schemas.jobs import ProcessingJobRead
from app.services.job_service import retry_job

router = APIRouter(prefix="/jobs", tags=["Background Jobs"])


def job_scope(user: User):
    return True if user.role == "admin" else Document.user_id == user.id


@router.get("", response_model=list[ProcessingJobRead])
async def list_jobs(
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ProcessingJob)
        .join(Document, Document.id == ProcessingJob.document_id)
        .where(job_scope(user))
        .order_by(ProcessingJob.created_at.desc())
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{job_id}", response_model=ProcessingJobRead)
async def get_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ProcessingJob)
        .join(Document, Document.id == ProcessingJob.document_id)
        .where(ProcessingJob.id == job_id, job_scope(user))
    )
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="Processing job not found.")
    return job


@router.post("/{job_id}/retry", response_model=ProcessingJobRead)
async def retry_failed_job(
    job_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(ProcessingJob)
        .join(Document, Document.id == ProcessingJob.document_id)
        .where(ProcessingJob.id == job_id, job_scope(user))
    )
    job = result.scalar_one_or_none()
    if job is None:
        raise HTTPException(status_code=404, detail="Processing job not found.")
    try:
        return await retry_job(db, job)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT, detail=str(exc)
        ) from exc

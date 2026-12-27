"""PostgreSQL queue operations with row-level locking and lease recovery."""

from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.processing_job import ProcessingJob


async def enqueue_document_job(db: AsyncSession, document_id: UUID) -> ProcessingJob:
    # Serialize submissions for one document until the caller commits.
    await db.execute(
        select(func.pg_advisory_xact_lock(func.hashtext(str(document_id))))
    )
    result = await db.execute(
        select(ProcessingJob)
        .where(
            ProcessingJob.document_id == document_id,
            ProcessingJob.job_type == "document_pipeline",
            ProcessingJob.status.in_(["queued", "processing"]),
        )
        .order_by(ProcessingJob.created_at.desc())
        .limit(1)
    )
    job = result.scalar_one_or_none()
    if job is None:
        job = ProcessingJob(
            document_id=document_id, job_type="document_pipeline", status="queued"
        )
        db.add(job)
        await db.flush()
    return job


async def claim_next_job(db: AsyncSession, worker_id: str) -> ProcessingJob | None:
    now = datetime.now(UTC)
    result = await db.execute(
        select(ProcessingJob)
        .where(ProcessingJob.status == "queued", ProcessingJob.available_at <= now)
        .order_by(ProcessingJob.created_at)
        .limit(1)
        .with_for_update(skip_locked=True)
    )
    job = result.scalar_one_or_none()
    if job is None:
        return None
    job.status = "processing"
    job.attempt_count += 1
    job.worker_id = worker_id
    job.locked_at = now
    job.started_at = job.started_at or now
    job.error_message = None
    await db.commit()
    await db.refresh(job)
    return job


async def heartbeat_job(db: AsyncSession, job_id: UUID, worker_id: str) -> None:
    await db.execute(
        update(ProcessingJob)
        .where(
            ProcessingJob.id == job_id,
            ProcessingJob.status == "processing",
            ProcessingJob.worker_id == worker_id,
        )
        .values(locked_at=datetime.now(UTC))
    )
    await db.commit()


async def recover_stale_jobs(db: AsyncSession, lease_seconds: int) -> int:
    now = datetime.now(UTC)
    result = await db.execute(
        select(ProcessingJob)
        .where(
            ProcessingJob.status == "processing",
            ProcessingJob.locked_at < now - timedelta(seconds=lease_seconds),
        )
        .with_for_update(skip_locked=True)
    )
    stale = list(result.scalars().all())
    for job in stale:
        job.worker_id = None
        job.locked_at = None
        if job.attempt_count >= job.max_attempts:
            job.status = "failed"
            job.completed_at = now
            job.error_message = "Worker lease expired; maximum attempts reached."
            document = await db.get(Document, job.document_id)
            if document:
                document.status = "failed"
        else:
            job.status = "queued"
            job.available_at = now
            job.error_message = "Worker lease expired; returned to queue."
    await db.commit()
    return len(stale)


async def finish_job(db: AsyncSession, job_id: UUID, worker_id: str) -> None:
    job = await db.get(ProcessingJob, job_id)
    if not job or job.status != "processing" or job.worker_id != worker_id:
        return
    job.status = "completed"
    job.completed_at = datetime.now(UTC)
    job.worker_id = None
    job.locked_at = None
    job.error_message = None
    await db.commit()


async def fail_job(db: AsyncSession, job_id: UUID, worker_id: str, error: str) -> None:
    job = await db.get(ProcessingJob, job_id)
    if not job or job.status != "processing" or job.worker_id != worker_id:
        return
    now = datetime.now(UTC)
    job.error_message = error[:4000]
    job.worker_id = None
    job.locked_at = None
    if job.attempt_count < job.max_attempts:
        job.status = "queued"
        job.available_at = now + timedelta(
            seconds=min(300, 2 ** (job.attempt_count - 1))
        )
    else:
        job.status = "failed"
        job.completed_at = now
        document = await db.get(Document, job.document_id)
        if document:
            document.status = "failed"
    await db.commit()


async def retry_job(db: AsyncSession, job: ProcessingJob) -> ProcessingJob:
    if job.status != "failed":
        raise ValueError("Only failed jobs can be retried.")
    job.status = "queued"
    job.attempt_count = 0
    job.available_at = datetime.now(UTC)
    job.worker_id = None
    job.locked_at = None
    job.started_at = None
    job.completed_at = None
    job.error_message = None
    document = await db.get(Document, job.document_id)
    if document:
        document.status = "uploaded"
    await db.commit()
    await db.refresh(job)
    return job

"""Database aggregation services with tenant-aware filters."""

from datetime import UTC, date, datetime, time, timedelta
from uuid import UUID

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.document_analysis import DocumentAnalysis
from app.models.document_classification import DocumentClassification
from app.models.processing_job import ProcessingJob


def _count_items(rows):
    total = sum(count for _, count in rows)
    return [
        {
            "name": name or "unknown",
            "count": count,
            "percentage": round(count * 100 / total, 2) if total else 0.0,
        }
        for name, count in rows
    ]


def _document_scope(user_id):
    return True if user_id is None else Document.user_id == user_id


async def get_overview(db: AsyncSession, user_id: UUID | None = None) -> dict:
    scope = _document_scope(user_id)
    total = await db.scalar(select(func.count(Document.id)).where(scope))
    processed = await db.scalar(
        select(func.count(DocumentAnalysis.id))
        .join(Document, Document.id == DocumentAnalysis.document_id)
        .where(scope)
    )
    classified = await db.scalar(
        select(func.count(DocumentClassification.id))
        .join(Document, Document.id == DocumentClassification.document_id)
        .where(scope)
    )
    jobs = await db.scalar(
        select(func.count(ProcessingJob.id))
        .join(Document, Document.id == ProcessingJob.document_id)
        .where(scope)
    )
    return {
        "total_documents": total or 0,
        "processed_documents": processed or 0,
        "classified_documents": classified or 0,
        "total_processing_jobs": jobs or 0,
    }


async def get_category_distribution(
    db: AsyncSession, user_id: UUID | None = None
) -> dict:
    result = await db.execute(
        select(DocumentClassification.category, func.count(DocumentClassification.id))
        .join(Document, Document.id == DocumentClassification.document_id)
        .where(_document_scope(user_id))
        .group_by(DocumentClassification.category)
        .order_by(func.count(DocumentClassification.id).desc())
    )
    rows = result.all()
    return {
        "total_classified": sum(n for _, n in rows),
        "categories": _count_items(rows),
    }


async def get_processing_stats(db: AsyncSession, user_id: UUID | None = None) -> dict:
    jobs = await db.execute(
        select(ProcessingJob.status, func.count(ProcessingJob.id))
        .join(Document, Document.id == ProcessingJob.document_id)
        .where(_document_scope(user_id))
        .group_by(ProcessingJob.status)
        .order_by(ProcessingJob.status)
    )
    docs = await db.execute(
        select(Document.status, func.count(Document.id))
        .where(_document_scope(user_id))
        .group_by(Document.status)
        .order_by(Document.status)
    )
    jr, dr = jobs.all(), docs.all()
    return {
        "total_jobs": sum(n for _, n in jr),
        "jobs_by_status": _count_items(jr),
        "documents_by_status": _count_items(dr),
    }


async def get_upload_trend(
    db: AsyncSession, days: int, user_id: UUID | None = None
) -> dict:
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)
    start_dt = datetime.combine(start_date, time.min, tzinfo=UTC)
    result = await db.execute(
        select(func.date(Document.created_at), func.count(Document.id))
        .where(Document.created_at >= start_dt, _document_scope(user_id))
        .group_by(func.date(Document.created_at))
        .order_by(func.date(Document.created_at))
    )
    counts = {
        d if isinstance(d, date) else date.fromisoformat(str(d)): n
        for d, n in result.all()
    }
    items = [
        {
            "date": start_date + timedelta(days=i),
            "count": counts.get(start_date + timedelta(days=i), 0),
        }
        for i in range(days)
    ]
    return {
        "days": days,
        "total_uploads": sum(x["count"] for x in items),
        "items": items,
    }


async def get_file_type_distribution(
    db: AsyncSession, user_id: UUID | None = None
) -> dict:
    result = await db.execute(
        select(Document.mime_type, func.count(Document.id))
        .where(_document_scope(user_id))
        .group_by(Document.mime_type)
        .order_by(func.count(Document.id).desc())
    )
    rows = result.all()
    return {
        "total_documents": sum(n for _, n in rows),
        "file_types": _count_items(rows),
    }

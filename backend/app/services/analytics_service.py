"""Database aggregation services for document analytics."""

from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.document_analysis import DocumentAnalysis
from app.models.document_classification import DocumentClassification
from app.models.processing_job import ProcessingJob


def _count_items(rows: list[tuple[str, int]]) -> list[dict]:
    """Convert grouped database rows into count and percentage items."""
    total = sum(count for _, count in rows)

    return [
        {
            "name": name or "unknown",
            "count": count,
            "percentage": round(count * 100 / total, 2) if total else 0.0,
        }
        for name, count in rows
    ]


async def get_overview(db: AsyncSession) -> dict:
    """Return high-level document platform metrics."""
    total_documents = await db.scalar(select(func.count()).select_from(Document))
    processed_documents = await db.scalar(
        select(func.count()).select_from(DocumentAnalysis)
    )
    classified_documents = await db.scalar(
        select(func.count()).select_from(DocumentClassification)
    )
    total_jobs = await db.scalar(select(func.count()).select_from(ProcessingJob))

    return {
        "total_documents": total_documents or 0,
        "processed_documents": processed_documents or 0,
        "classified_documents": classified_documents or 0,
        "total_processing_jobs": total_jobs or 0,
    }


async def get_category_distribution(db: AsyncSession) -> dict:
    """Return document classification counts by category."""
    result = await db.execute(
        select(
            DocumentClassification.category,
            func.count(DocumentClassification.id),
        )
        .group_by(DocumentClassification.category)
        .order_by(func.count(DocumentClassification.id).desc())
    )

    rows = [(name, count) for name, count in result.all()]
    return {
        "total_classified": sum(count for _, count in rows),
        "categories": _count_items(rows),
    }


async def get_processing_stats(db: AsyncSession) -> dict:
    """Return processing-job and document status counts."""
    job_result = await db.execute(
        select(
            ProcessingJob.status,
            func.count(ProcessingJob.id),
        )
        .group_by(ProcessingJob.status)
        .order_by(ProcessingJob.status)
    )

    document_result = await db.execute(
        select(
            Document.status,
            func.count(Document.id),
        )
        .group_by(Document.status)
        .order_by(Document.status)
    )

    job_rows = [(name, count) for name, count in job_result.all()]
    document_rows = [(name, count) for name, count in document_result.all()]

    return {
        "total_jobs": sum(count for _, count in job_rows),
        "jobs_by_status": _count_items(job_rows),
        "documents_by_status": _count_items(document_rows),
    }


async def get_upload_trend(db: AsyncSession, days: int) -> dict:
    """Return daily upload counts, including days with zero uploads."""
    end_date = date.today()
    start_date = end_date - timedelta(days=days - 1)
    start_datetime = datetime.combine(
        start_date,
        time.min,
        tzinfo=UTC,
    )

    result = await db.execute(
        select(
            func.date(Document.created_at),
            func.count(Document.id),
        )
        .where(Document.created_at >= start_datetime)
        .group_by(func.date(Document.created_at))
        .order_by(func.date(Document.created_at))
    )

    counts = {
        day if isinstance(day, date) else date.fromisoformat(str(day)): count
        for day, count in result.all()
    }

    items = [
        {
            "date": start_date + timedelta(days=offset),
            "count": counts.get(
                start_date + timedelta(days=offset),
                0,
            ),
        }
        for offset in range(days)
    ]

    return {
        "days": days,
        "total_uploads": sum(item["count"] for item in items),
        "items": items,
    }


async def get_file_type_distribution(db: AsyncSession) -> dict:
    """Return uploaded document counts grouped by MIME type."""
    result = await db.execute(
        select(
            Document.mime_type,
            func.count(Document.id),
        )
        .group_by(Document.mime_type)
        .order_by(func.count(Document.id).desc())
    )

    rows = [(name, count) for name, count in result.all()]
    return {
        "total_documents": sum(count for _, count in rows),
        "file_types": _count_items(rows),
    }

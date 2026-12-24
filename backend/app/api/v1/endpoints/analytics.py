"""Document analytics API endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.schemas.analytics import (
    CategoryDistributionRead,
    FileTypeDistributionRead,
    OverviewRead,
    ProcessingRead,
    UploadTrendRead,
)
from app.services.analytics_service import (
    get_category_distribution,
    get_file_type_distribution,
    get_overview,
    get_processing_stats,
    get_upload_trend,
)

router = APIRouter(
    prefix="/analytics",
    tags=["Document Analytics"],
)


@router.get("/overview", response_model=OverviewRead)
async def analytics_overview(
    db: AsyncSession = Depends(get_db),
) -> OverviewRead:
    """Get document platform overview metrics."""
    return OverviewRead.model_validate(await get_overview(db))


@router.get("/categories", response_model=CategoryDistributionRead)
async def analytics_categories(
    db: AsyncSession = Depends(get_db),
) -> CategoryDistributionRead:
    """Get document classification category distribution."""
    return CategoryDistributionRead.model_validate(await get_category_distribution(db))


@router.get("/processing", response_model=ProcessingRead)
async def analytics_processing(
    db: AsyncSession = Depends(get_db),
) -> ProcessingRead:
    """Get document and processing-job status statistics."""
    return ProcessingRead.model_validate(await get_processing_stats(db))


@router.get("/uploads", response_model=UploadTrendRead)
async def analytics_uploads(
    days: int = Query(default=30, ge=7, le=365),
    db: AsyncSession = Depends(get_db),
) -> UploadTrendRead:
    """Get daily upload counts for the requested period."""
    return UploadTrendRead.model_validate(await get_upload_trend(db, days))


@router.get("/file-types", response_model=FileTypeDistributionRead)
async def analytics_file_types(
    db: AsyncSession = Depends(get_db),
) -> FileTypeDistributionRead:
    """Get uploaded document distribution by MIME type."""
    return FileTypeDistributionRead.model_validate(await get_file_type_distribution(db))

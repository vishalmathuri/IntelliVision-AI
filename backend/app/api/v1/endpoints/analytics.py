"""Tenant-aware analytics API."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.user import User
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

router = APIRouter(prefix="/analytics", tags=["Document Analytics"])


def _scope(user: User):
    return None if user.role == "admin" else user.id


@router.get("/overview", response_model=OverviewRead)
async def analytics_overview(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    return OverviewRead.model_validate(await get_overview(db, _scope(user)))


@router.get("/categories", response_model=CategoryDistributionRead)
async def analytics_categories(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    return CategoryDistributionRead.model_validate(
        await get_category_distribution(db, _scope(user))
    )


@router.get("/processing", response_model=ProcessingRead)
async def analytics_processing(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    return ProcessingRead.model_validate(await get_processing_stats(db, _scope(user)))


@router.get("/uploads", response_model=UploadTrendRead)
async def analytics_uploads(
    days: int = Query(30, ge=7, le=365),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return UploadTrendRead.model_validate(
        await get_upload_trend(db, days, _scope(user))
    )


@router.get("/file-types", response_model=FileTypeDistributionRead)
async def analytics_file_types(
    db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)
):
    return FileTypeDistributionRead.model_validate(
        await get_file_type_distribution(db, _scope(user))
    )

"""Response schemas for document analytics."""

from datetime import date

from pydantic import BaseModel


class OverviewRead(BaseModel):
    total_documents: int
    processed_documents: int
    classified_documents: int
    total_processing_jobs: int


class CountItem(BaseModel):
    name: str
    count: int
    percentage: float = 0.0


class CategoryDistributionRead(BaseModel):
    total_classified: int
    categories: list[CountItem]


class ProcessingRead(BaseModel):
    total_jobs: int
    jobs_by_status: list[CountItem]
    documents_by_status: list[CountItem]


class UploadTrendItem(BaseModel):
    date: date
    count: int


class UploadTrendRead(BaseModel):
    days: int
    total_uploads: int
    items: list[UploadTrendItem]


class FileTypeDistributionRead(BaseModel):
    total_documents: int
    file_types: list[CountItem]

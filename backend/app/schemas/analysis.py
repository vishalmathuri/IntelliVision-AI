# app/schemas/analysis.py

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class EntityRead(BaseModel):
    text: str
    label: str
    description: str = ""


class DocumentAnalysisRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    document_id: UUID
    summary: str
    entities: list[EntityRead]
    extraction_method: str
    page_count: int
    word_count: int
    character_count: int
    created_at: datetime
    updated_at: datetime


class DocumentTextRead(BaseModel):
    document_id: UUID
    extracted_text: str
    character_count: int
    word_count: int


class AnalysisMessage(BaseModel):
    message: str = Field(..., description="Processing result")
    document_id: UUID
    analysis: DocumentAnalysisRead

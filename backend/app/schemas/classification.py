"""Pydantic schemas for document classification."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ClassificationRead(BaseModel):
    """Classification result returned by the API."""

    model_config = ConfigDict(from_attributes=True)

    id: UUID
    document_id: UUID
    category: str
    confidence: float = Field(ge=0.0, le=1.0)
    probabilities: dict[str, float]
    model_version: str
    created_at: datetime
    updated_at: datetime

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class DocumentIndexResponse(BaseModel):
    message: str
    document_id: UUID
    chunks_created: int
    embedding_model: str


class QuestionRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    top_k: int = Field(default=5, ge=1, le=10)


class SourceChunk(BaseModel):
    chunk_id: UUID
    chunk_index: int
    content: str
    similarity: float

    model_config = ConfigDict(from_attributes=True)


class QuestionResponse(BaseModel):
    document_id: UUID
    question: str
    answer: str
    sources: list[SourceChunk]

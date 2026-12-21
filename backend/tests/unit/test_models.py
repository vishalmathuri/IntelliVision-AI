from app.db.base import Base
from app.models import Document, ProcessingJob


def test_document_model_registered():
    assert "documents" in Base.metadata.tables
    assert Document.__tablename__ == "documents"


def test_processing_job_model_registered():
    assert "processing_jobs" in Base.metadata.tables
    assert ProcessingJob.__tablename__ == "processing_jobs"


def test_processing_job_document_foreign_key():
    table = Base.metadata.tables["processing_jobs"]

    foreign_keys = list(table.foreign_keys)

    assert len(foreign_keys) == 1
    assert foreign_keys[0].target_fullname == "documents.id"

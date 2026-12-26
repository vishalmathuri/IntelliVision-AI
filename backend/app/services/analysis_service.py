from pathlib import Path
from uuid import UUID

from fastapi.concurrency import run_in_threadpool
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document import Document
from app.models.document_analysis import DocumentAnalysis
from app.pipelines.extraction.dispatcher import extract_document
from app.pipelines.nlp.pipeline import analyze_text

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STORAGE_ROOT = (PROJECT_ROOT / "storage").resolve()


async def process_document(db: AsyncSession, document_id: UUID) -> DocumentAnalysis:
    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()
    if document is None:
        raise LookupError("Document not found.")
    file_path = (STORAGE_ROOT / document.storage_path).resolve()
    if not file_path.is_relative_to(STORAGE_ROOT):
        raise ValueError("Document path is outside the storage directory.")
    if not file_path.is_file():
        raise FileNotFoundError("The stored document file does not exist.")
    document.status = "processing"
    await db.commit()
    try:

        def run_pipeline(path: Path):
            extracted, count, method = extract_document(path)
            return extracted, count, method, analyze_text(extracted)

        (
            extracted_text,
            page_count,
            extraction_method,
            nlp_result,
        ) = await run_in_threadpool(run_pipeline, file_path)
        existing = await db.execute(
            select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
        )
        analysis = existing.scalar_one_or_none()

        values = {
            "extracted_text": extracted_text,
            "summary": nlp_result["summary"],
            "entities": nlp_result["entities"],
            "extraction_method": extraction_method,
            "page_count": page_count,
            "word_count": nlp_result["word_count"],
            "character_count": nlp_result["character_count"],
        }
        if analysis is None:
            analysis = DocumentAnalysis(document_id=document_id, **values)
            db.add(analysis)
        else:
            for key, value in values.items():
                setattr(analysis, key, value)
        document.status = "processed"
        await db.commit()
        await db.refresh(analysis)
        return analysis
    except Exception:
        await db.rollback()
        failed = await db.get(Document, document_id)
        if failed is not None:
            failed.status = "failed"
            await db.commit()
        raise


async def get_document_analysis(
    db: AsyncSession, document_id: UUID
) -> DocumentAnalysis | None:
    result = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
    )
    return result.scalar_one_or_none()

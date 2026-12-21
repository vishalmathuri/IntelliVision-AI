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


async def process_document(
    db: AsyncSession,
    document_id: UUID,
) -> DocumentAnalysis:
    """Extract, analyze, and persist a document's content."""

    result = await db.execute(select(Document).where(Document.id == document_id))
    document = result.scalar_one_or_none()

    if document is None:
        raise LookupError("Document not found.")

    file_path = (STORAGE_ROOT / document.storage_path).resolve()

    # Prevent paths outside the configured storage directory.
    if not file_path.is_relative_to(STORAGE_ROOT):
        raise ValueError("Document path is outside the storage directory.")

    if not file_path.is_file():
        raise FileNotFoundError("The stored document file does not exist.")

    def run_analysis_pipeline(path: Path):
        extracted, count, method = extract_document(path)
        result = analyze_text(extracted)
        return extracted, count, method, result

    (
        extracted_text,
        page_count,
        extraction_method,
        nlp_result,
    ) = await run_in_threadpool(run_analysis_pipeline, file_path)

    existing_result = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
    )
    analysis = existing_result.scalar_one_or_none()

    if analysis is None:
        analysis = DocumentAnalysis(
            document_id=document_id,
            extracted_text=extracted_text,
            summary=nlp_result["summary"],
            entities=nlp_result["entities"],
            extraction_method=extraction_method,
            page_count=page_count,
            word_count=nlp_result["word_count"],
            character_count=nlp_result["character_count"],
        )
        db.add(analysis)
    else:
        analysis.extracted_text = extracted_text
        analysis.summary = nlp_result["summary"]
        analysis.entities = nlp_result["entities"]
        analysis.extraction_method = extraction_method
        analysis.page_count = page_count
        analysis.word_count = nlp_result["word_count"]
        analysis.character_count = nlp_result["character_count"]

    await db.commit()
    await db.refresh(analysis)

    return analysis


async def get_document_analysis(
    db: AsyncSession,
    document_id: UUID,
) -> DocumentAnalysis | None:
    result = await db.execute(
        select(DocumentAnalysis).where(DocumentAnalysis.document_id == document_id)
    )
    return result.scalar_one_or_none()

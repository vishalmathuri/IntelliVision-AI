# app/api/v1/endpoints/analysis.py

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.document_analysis import DocumentAnalysis
from app.schemas.analysis import (
    AnalysisMessage,
    DocumentAnalysisRead,
    DocumentTextRead,
)
from app.services.analysis_service import (
    get_document_analysis,
    process_document,
)

router = APIRouter(
    prefix="/documents",
    tags=["Document Intelligence"],
)


def serialize_analysis(
    analysis: DocumentAnalysis,
) -> DocumentAnalysisRead:
    return DocumentAnalysisRead.model_validate(analysis)


@router.post(
    "/{document_id}/process",
    response_model=AnalysisMessage,
    status_code=status.HTTP_200_OK,
)
async def process_document_endpoint(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    try:
        # The processing service performs CPU-intensive extraction and NLP.
        # This endpoint currently calls it directly; the extraction and NLP
        # operations are synchronous within the service.
        analysis = await process_document(db, document_id)

        return AnalysisMessage(
            message="Document processed successfully.",
            document_id=document_id,
            analysis=serialize_analysis(analysis),
        )

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc

    except (ValueError, FileNotFoundError) as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        await db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Document processing failed.",
        ) from exc


@router.get(
    "/{document_id}/analysis",
    response_model=DocumentAnalysisRead,
)
async def read_document_analysis(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    analysis = await get_document_analysis(db, document_id)

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found. Process the document first.",
        )

    return serialize_analysis(analysis)


@router.get(
    "/{document_id}/text",
    response_model=DocumentTextRead,
)
async def read_document_text(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
):
    analysis = await get_document_analysis(db, document_id)

    if analysis is None:
        raise HTTPException(
            status_code=404,
            detail="Extracted text not found. Process the document first.",
        )

    return DocumentTextRead(
        document_id=document_id,
        extracted_text=analysis.extracted_text,
        character_count=analysis.character_count,
        word_count=analysis.word_count,
    )

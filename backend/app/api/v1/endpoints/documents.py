import shutil
from uuid import UUID

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.db.session import get_db
from app.models.document import Document
from app.models.user import User
from app.schemas.document import DocumentRead
from app.services.document_service import (
    DOCUMENT_STORAGE,
    STORAGE_ROOT,
    save_uploaded_document,
)
from app.services.document_validator import DocumentValidationError

router = APIRouter(prefix="/documents", tags=["Documents"])


def owned_query(user: User):
    return True if user.role == "admin" else Document.user_id == user.id


async def require_document(db: AsyncSession, document_id: UUID, user: User) -> Document:
    result = await db.execute(
        select(Document).where(Document.id == document_id, owned_query(user))
    )
    doc = result.scalar_one_or_none()
    if doc is None:
        raise HTTPException(status_code=404, detail="Document not found.")
    return doc


@router.post(
    "/upload", response_model=DocumentRead, status_code=status.HTTP_201_CREATED
)
async def upload_document(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    try:
        return await save_uploaded_document(file, db, user.id)
    except DocumentValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("", response_model=list[DocumentRead])
async def list_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    result = await db.execute(
        select(Document)
        .where(owned_query(user))
        .order_by(Document.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return await require_document(db, document_id, user)


@router.get("/{document_id}/download")
async def download_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = await require_document(db, document_id, user)
    path = (STORAGE_ROOT / document.storage_path).resolve()
    try:
        path.relative_to(DOCUMENT_STORAGE.resolve())
    except ValueError as exc:
        raise HTTPException(
            status_code=500, detail="Invalid document storage path."
        ) from exc
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Stored document file not found.")
    return FileResponse(
        path=path, media_type=document.mime_type, filename=document.original_filename
    )


@router.delete("/{document_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_document(
    document_id: UUID,
    db: AsyncSession = Depends(get_db),
    user: User = Depends(get_current_user),
):
    document = await require_document(db, document_id, user)
    path = (STORAGE_ROOT / document.storage_path).resolve()
    try:
        path.relative_to(DOCUMENT_STORAGE.resolve())
    except ValueError as exc:
        raise HTTPException(
            status_code=500, detail="Invalid document storage path."
        ) from exc
    await db.delete(document)
    await db.commit()
    if path.is_file():
        path.unlink()
    if path.parent.exists():
        shutil.rmtree(path.parent, ignore_errors=True)

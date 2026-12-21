import hashlib
import re
import shutil
import uuid
from pathlib import Path

import aiofiles
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.models.document import Document
from app.services.document_validator import (
    DocumentValidationError,
    validate_document_file,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
STORAGE_ROOT = PROJECT_ROOT / "storage"
DOCUMENT_STORAGE = STORAGE_ROOT / "documents"
TEMP_STORAGE = STORAGE_ROOT / "temp"

CHUNK_SIZE = 1024 * 1024


def sanitize_filename(filename: str) -> str:
    """Remove unsafe characters and path components from filenames."""

    filename = filename.replace("\\", "/")
    filename = filename.split("/")[-1].strip()

    safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", filename)
    safe_name = safe_name[:200]

    if not safe_name or safe_name.startswith("."):
        raise DocumentValidationError("Invalid filename.")

    return safe_name


async def save_uploaded_document(
    upload: UploadFile,
    db: AsyncSession,
) -> Document:
    """Validate, store and register an uploaded document."""

    original_filename = sanitize_filename(upload.filename or "")
    extension = Path(original_filename).suffix.lower()

    if not extension:
        raise DocumentValidationError("File extension is required.")

    if extension not in {
        ".pdf",
        ".docx",
        ".csv",
        ".png",
        ".jpg",
        ".jpeg",
        ".webp",
        ".tiff",
        ".bmp",
    }:
        raise DocumentValidationError("Unsupported file extension.")

    max_size = settings.max_upload_size_mb * 1024 * 1024

    document_id = uuid.uuid4()
    TEMP_STORAGE.mkdir(parents=True, exist_ok=True)

    temp_path = TEMP_STORAGE / f"{document_id}.upload"
    document_directory = DOCUMENT_STORAGE / str(document_id)
    final_path = document_directory / original_filename

    sha256 = hashlib.sha256()
    file_size = 0

    try:
        async with aiofiles.open(temp_path, "wb") as destination:
            while chunk := await upload.read(CHUNK_SIZE):
                file_size += len(chunk)

                if file_size > max_size:
                    raise DocumentValidationError(
                        f"File exceeds the {settings.max_upload_size_mb} MB limit."
                    )

                sha256.update(chunk)
                await destination.write(chunk)

        if file_size == 0:
            raise DocumentValidationError("Uploaded file is empty.")

        mime_type = validate_document_file(temp_path, extension)

        document_directory.mkdir(parents=True, exist_ok=True)
        shutil.move(str(temp_path), str(final_path))

        relative_path = str(final_path.relative_to(STORAGE_ROOT))

        document = Document(
            id=document_id,
            original_filename=original_filename,
            storage_path=relative_path,
            mime_type=mime_type,
            file_size=file_size,
            sha256_hash=sha256.hexdigest(),
            status="uploaded",
        )

        db.add(document)
        await db.commit()
        await db.refresh(document)

        return document

    except Exception:
        await db.rollback()

        if temp_path.exists():
            temp_path.unlink()

        if final_path.exists():
            final_path.unlink()

        if document_directory.exists():
            shutil.rmtree(document_directory, ignore_errors=True)

        raise

    finally:
        await upload.close()

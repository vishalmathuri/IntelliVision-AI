import csv
import io
import zipfile
from pathlib import Path

from PIL import Image

ALLOWED_EXTENSIONS = {
    ".pdf",
    ".docx",
    ".csv",
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".tiff",
    ".bmp",
}

IMAGE_MIME_TYPES = {
    "PNG": "image/png",
    "JPEG": "image/jpeg",
    "WEBP": "image/webp",
    "TIFF": "image/tiff",
    "BMP": "image/bmp",
}

MIME_TYPES = {
    ".pdf": "application/pdf",
    ".docx": (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    ),
    ".csv": "text/csv",
}


class DocumentValidationError(Exception):
    """Raised when an uploaded document is invalid."""


def validate_document_file(file_path: Path, extension: str) -> str:
    """Validate document contents and return the detected MIME type."""

    if extension not in ALLOWED_EXTENSIONS:
        raise DocumentValidationError("Unsupported file extension.")

    if not file_path.exists() or file_path.stat().st_size == 0:
        raise DocumentValidationError("The uploaded file is empty.")

    if extension == ".pdf":
        with file_path.open("rb") as file:
            if file.read(5) != b"%PDF-":
                raise DocumentValidationError("Invalid PDF file.")

        return MIME_TYPES[extension]

    if extension == ".docx":
        if not zipfile.is_zipfile(file_path):
            raise DocumentValidationError("Invalid DOCX file.")

        try:
            with zipfile.ZipFile(file_path) as archive:
                names = set(archive.namelist())

                if (
                    "[Content_Types].xml" not in names
                    or "word/document.xml" not in names
                ):
                    raise DocumentValidationError("Invalid Word document structure.")
        except zipfile.BadZipFile as exc:
            raise DocumentValidationError("Corrupt DOCX file.") from exc

        return MIME_TYPES[extension]

    if extension == ".csv":
        try:
            content = file_path.read_text(encoding="utf-8-sig")
            rows = list(csv.reader(io.StringIO(content)))

            if not rows:
                raise DocumentValidationError("CSV file contains no rows.")

        except (UnicodeDecodeError, csv.Error) as exc:
            raise DocumentValidationError(
                "Invalid CSV file. Expected UTF-8 encoded CSV."
            ) from exc

        return MIME_TYPES[extension]

    if extension in ALLOWED_EXTENSIONS:
        try:
            with Image.open(file_path) as image:
                image.verify()
                detected_format = image.format
        except Exception as exc:
            raise DocumentValidationError("Invalid or unsupported image file.") from exc

        mime_type = IMAGE_MIME_TYPES.get(detected_format)

        if mime_type is None:
            raise DocumentValidationError("Unsupported image format.")

        return mime_type

    raise DocumentValidationError("Unsupported file type.")

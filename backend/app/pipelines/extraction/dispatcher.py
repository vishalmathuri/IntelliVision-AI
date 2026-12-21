# app/pipelines/extraction/dispatcher.py

from pathlib import Path

from app.pipelines.extraction.csv_extractor import extract_csv
from app.pipelines.extraction.docx_extractor import extract_docx
from app.pipelines.extraction.pdf_extractor import extract_pdf
from app.pipelines.ocr.engine import extract_image_text

IMAGE_EXTENSIONS = {
    ".png",
    ".jpg",
    ".jpeg",
    ".webp",
    ".tiff",
    ".bmp",
}


def extract_document(path: Path) -> tuple[str, int, str]:
    """
    Dispatch extraction based on the document extension.

    Returns:
        extracted_text, page_or_record_count, extraction_method
    """
    extension = path.suffix.lower()

    if extension == ".pdf":
        text, count = extract_pdf(path)
        method = "pdf_text_and_ocr"

    elif extension == ".docx":
        text, count = extract_docx(path)
        method = "docx"

    elif extension == ".csv":
        text, count = extract_csv(path)
        method = "csv"

    elif extension in IMAGE_EXTENSIONS:
        text = extract_image_text(path)
        count = 1
        method = "image_ocr"

    else:
        raise ValueError(f"Unsupported document extension: {extension}")

    if not text.strip():
        raise ValueError("No readable text could be extracted from this document.")

    return text, count, method

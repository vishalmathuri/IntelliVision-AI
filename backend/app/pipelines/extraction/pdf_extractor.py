# app/pipelines/extraction/pdf_extractor.py

from pathlib import Path

import fitz
import pytesseract
from PIL import Image


def extract_pdf(path: Path) -> tuple[str, int]:
    """Extract embedded PDF text and OCR pages without usable text."""
    extracted_pages: list[str] = []

    with fitz.open(path) as pdf:
        page_count = len(pdf)

        for page in pdf:
            text = page.get_text("text").strip()

            if not text:
                pixmap = page.get_pixmap(
                    matrix=fitz.Matrix(2, 2),
                    alpha=False,
                )
                image = Image.frombytes(
                    "RGB",
                    (pixmap.width, pixmap.height),
                    pixmap.samples,
                )
                text = pytesseract.image_to_string(image).strip()

            extracted_pages.append(text)

    return "\n\n".join(extracted_pages), page_count

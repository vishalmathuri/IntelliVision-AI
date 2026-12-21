# app/pipelines/ocr/engine.py

from pathlib import Path

import pytesseract

from app.pipelines.ocr.preprocess import preprocess_image


def extract_image_text(path: Path) -> str:
    """Extract text from an image using OpenCV and Tesseract."""
    processed_image = preprocess_image(path)

    text = pytesseract.image_to_string(
        processed_image,
        config="--oem 3 --psm 6",
    )

    return text.strip()

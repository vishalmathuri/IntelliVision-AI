# app/pipelines/ocr/preprocess.py

from pathlib import Path

import cv2


def preprocess_image(path: Path):
    """Prepare an image for OCR."""
    image = cv2.imread(str(path), cv2.IMREAD_COLOR)

    if image is None:
        raise ValueError("Unable to read image for OCR.")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    height, width = gray.shape

    # Enlarge small images to improve OCR readability.
    if max(height, width) < 1600:
        gray = cv2.resize(
            gray,
            None,
            fx=2,
            fy=2,
            interpolation=cv2.INTER_CUBIC,
        )

    denoised = cv2.medianBlur(gray, 3)

    _, thresholded = cv2.threshold(
        denoised,
        0,
        255,
        cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    )

    return thresholded

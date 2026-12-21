# tests/unit/test_ocr.py

from pathlib import Path

import cv2
import numpy as np

from app.pipelines.ocr.preprocess import preprocess_image


def test_image_preprocessing(tmp_path: Path):
    path = tmp_path / "sample.png"

    image = np.full((300, 500, 3), 255, dtype=np.uint8)
    cv2.putText(
        image,
        "INTELLIVISION AI",
        (30, 150),
        cv2.FONT_HERSHEY_SIMPLEX,
        1.2,
        (0, 0, 0),
        2,
    )

    assert cv2.imwrite(str(path), image)

    processed = preprocess_image(path)

    assert processed is not None
    assert len(processed.shape) == 2
    assert processed.dtype == np.uint8
    assert processed.shape[0] > 0
    assert processed.shape[1] > 0

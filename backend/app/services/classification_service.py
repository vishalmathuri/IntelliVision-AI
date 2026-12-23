"""Document classification inference and database persistence."""

import json
from functools import lru_cache
from pathlib import Path
from typing import Any
from uuid import UUID

import tensorflow as tf
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.document_classification import DocumentClassification

BACKEND_ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = BACKEND_ROOT / "storage/models/document_classifier.keras"
METADATA_PATH = BACKEND_ROOT / "storage/models/document_classifier_metadata.json"


@lru_cache(maxsize=1)
def load_classifier() -> tuple[tf.keras.Model, dict[str, Any]]:
    """Load the trained model and metadata once per process."""
    if not MODEL_PATH.is_file() or not METADATA_PATH.is_file():
        raise FileNotFoundError(
            "Classifier model is missing. Train it with "
            "'uv run python -m app.ml.train_classifier'."
        )

    model = tf.keras.models.load_model(MODEL_PATH)
    metadata = json.loads(METADATA_PATH.read_text(encoding="utf-8"))
    return model, metadata


def predict_category(text: str) -> dict[str, Any]:
    """Predict a document category from extracted text."""
    cleaned_text = text.strip()
    if not cleaned_text:
        raise ValueError("Document text is empty.")

    model, metadata = load_classifier()
    class_names = metadata["class_names"]

    predictions = model.predict(
        tf.constant([cleaned_text], dtype=tf.string),
        verbose=0,
    )[0]

    probabilities = {
        name: float(probability)
        for name, probability in zip(class_names, predictions, strict=True)
    }
    category = max(probabilities, key=probabilities.get)

    return {
        "category": category,
        "confidence": probabilities[category],
        "probabilities": probabilities,
        "model_version": metadata["model_version"],
    }


async def persist_classification(
    db: AsyncSession,
    document_id: UUID,
    prediction: dict[str, Any],
) -> dict[str, Any]:
    """Insert or update a classification result."""
    existing_result = await db.execute(
        select(DocumentClassification).where(
            DocumentClassification.document_id == document_id
        )
    )
    classification = existing_result.scalar_one_or_none()

    if classification is None:
        classification = DocumentClassification(
            document_id=document_id,
            **prediction,
        )
        db.add(classification)
    else:
        classification.category = prediction["category"]
        classification.confidence = prediction["confidence"]
        classification.probabilities = prediction["probabilities"]
        classification.model_version = prediction["model_version"]

    await db.commit()
    await db.refresh(classification)

    return {
        "id": classification.id,
        "document_id": classification.document_id,
        "category": classification.category,
        "confidence": classification.confidence,
        "probabilities": classification.probabilities,
        "model_version": classification.model_version,
        "created_at": classification.created_at,
        "updated_at": classification.updated_at,
    }

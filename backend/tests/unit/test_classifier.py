"""Tests for document classification inference."""

from unittest.mock import patch

import numpy as np
import pytest

from app.services.classification_service import predict_category


class FakeModel:
    """Small deterministic model for testing inference output."""

    def predict(self, inputs, verbose=0):
        assert len(inputs) == 1
        return np.asarray([[0.05, 0.80, 0.05, 0.03, 0.04, 0.03]])


def test_predict_category_returns_probabilities():
    metadata = {
        "class_names": [
            "contract",
            "invoice",
            "other",
            "report",
            "research_paper",
            "resume",
        ],
        "model_version": "test",
    }

    with patch(
        "app.services.classification_service.load_classifier",
        return_value=(FakeModel(), metadata),
    ):
        result = predict_category("An invoice with a payment due date.")

    assert result["category"] == "invoice"
    assert result["confidence"] == pytest.approx(0.80)
    assert result["model_version"] == "test"
    assert set(result["probabilities"]) == set(metadata["class_names"])


def test_predict_category_rejects_empty_text():
    with pytest.raises(ValueError, match="empty"):
        predict_category("   ")

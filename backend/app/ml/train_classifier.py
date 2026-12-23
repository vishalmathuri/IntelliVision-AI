"""Train and evaluate the document classification model."""

import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import tensorflow as tf
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from app.ml.classifier import build_classifier

BACKEND_ROOT = Path(__file__).resolve().parents[2]
DATASET_PATH = BACKEND_ROOT / "data/classification/documents.csv"
MODEL_DIR = BACKEND_ROOT / "storage/models"
MODEL_PATH = MODEL_DIR / "document_classifier.keras"
METADATA_PATH = MODEL_DIR / "document_classifier_metadata.json"

SEED = 42
MAX_TOKENS = 5000
SEQUENCE_LENGTH = 300
EPOCHS = 40
BATCH_SIZE = 8


def make_dataset(
    texts: np.ndarray,
    labels: np.ndarray,
    shuffle: bool = False,
) -> tf.data.Dataset:
    """Create a TensorFlow dataset with explicit string tensors."""
    text_tensor = tf.constant(texts.tolist(), dtype=tf.string)
    label_tensor = tf.constant(labels.astype("int32"), dtype=tf.int32)

    dataset = tf.data.Dataset.from_tensor_slices((text_tensor, label_tensor))

    if shuffle:
        dataset = dataset.shuffle(
            buffer_size=len(texts),
            seed=SEED,
            reshuffle_each_iteration=True,
        )

    return dataset.batch(BATCH_SIZE).prefetch(1)


def main() -> None:
    """Train, evaluate and save the classifier."""
    random.seed(SEED)
    np.random.seed(SEED)
    tf.keras.utils.set_random_seed(SEED)

    if not DATASET_PATH.is_file():
        raise FileNotFoundError(f"Dataset not found: {DATASET_PATH}")

    data = pd.read_csv(DATASET_PATH)
    data = data.dropna(subset=["text", "label"])
    data["text"] = data["text"].astype(str).str.strip()
    data["label"] = data["label"].astype(str).str.strip()
    data = data[(data["text"] != "") & (data["label"] != "")]

    encoder = LabelEncoder()
    labels = encoder.fit_transform(data["label"])
    texts = data["text"].to_numpy(dtype=str)

    train_texts, test_texts, train_labels, test_labels = train_test_split(
        texts,
        labels,
        test_size=0.25,
        random_state=SEED,
        stratify=labels,
    )

    train_texts, val_texts, train_labels, val_labels = train_test_split(
        train_texts,
        train_labels,
        test_size=0.2,
        random_state=SEED,
        stratify=train_labels,
    )

    vectorizer = tf.keras.layers.TextVectorization(
        max_tokens=MAX_TOKENS,
        output_mode="int",
        output_sequence_length=SEQUENCE_LENGTH,
        standardize="lower_and_strip_punctuation",
    )

    vectorizer.adapt(
        tf.data.Dataset.from_tensor_slices(
            tf.constant(train_texts.tolist(), dtype=tf.string)
        ).batch(BATCH_SIZE)
    )

    model = build_classifier(vectorizer, len(encoder.classes_))

    train_ds = make_dataset(train_texts, train_labels, shuffle=True)
    val_ds = make_dataset(val_texts, val_labels)
    test_ds = make_dataset(test_texts, test_labels)

    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True,
    )

    model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=EPOCHS,
        callbacks=[early_stopping],
        verbose=1,
    )

    test_loss, test_accuracy = model.evaluate(test_ds, verbose=0)

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model.save(MODEL_PATH)

    metadata = {
        "model_version": "1.0.0",
        "class_names": encoder.classes_.tolist(),
        "test_loss": float(test_loss),
        "test_accuracy": float(test_accuracy),
        "dataset_size": len(data),
        "training_size": len(train_texts),
        "validation_size": len(val_texts),
        "test_size": len(test_texts),
        "seed": SEED,
        "warning": (
            "Small synthetic dataset. Metrics do not establish "
            "real-world generalization."
        ),
    }

    METADATA_PATH.write_text(
        json.dumps(metadata, indent=2),
        encoding="utf-8",
    )

    print("\nTraining completed successfully.")
    print("Model:", MODEL_PATH)
    print("Metadata:", METADATA_PATH)
    print("Categories:", encoder.classes_.tolist())
    print(f"Test accuracy: {test_accuracy:.4f}")
    print(f"Test loss: {test_loss:.4f}")


if __name__ == "__main__":
    main()

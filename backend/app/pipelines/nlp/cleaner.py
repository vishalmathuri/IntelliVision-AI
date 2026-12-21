# app/pipelines/nlp/cleaner.py

import re
import unicodedata


def clean_text(text: str) -> str:
    """Normalize extracted text while preserving useful structure."""
    text = unicodedata.normalize("NFKC", text)

    text = text.replace("\x00", " ")
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove excessive whitespace without removing paragraph boundaries.
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()

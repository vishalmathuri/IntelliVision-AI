# app/pipelines/nlp/summarizer.py

import re
from collections import Counter

STOP_WORDS = {
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "been",
    "but",
    "by",
    "for",
    "from",
    "has",
    "have",
    "he",
    "her",
    "his",
    "in",
    "is",
    "it",
    "its",
    "of",
    "on",
    "or",
    "our",
    "she",
    "that",
    "the",
    "their",
    "them",
    "there",
    "these",
    "they",
    "this",
    "to",
    "was",
    "we",
    "were",
    "will",
    "with",
    "you",
    "your",
}


def summarize_text(text: str, max_sentences: int = 5) -> str:
    """Generate a simple frequency-based extractive summary."""
    if max_sentences < 1:
        raise ValueError("max_sentences must be at least 1.")

    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]

    if not sentences:
        return ""

    if len(sentences) <= max_sentences:
        return " ".join(sentences)

    words = re.findall(r"\b[a-zA-Z]{2,}\b", text.lower())
    frequencies = Counter(word for word in words if word not in STOP_WORDS)

    if not frequencies:
        return " ".join(sentences[:max_sentences])

    maximum = max(frequencies.values())
    normalized = {word: count / maximum for word, count in frequencies.items()}

    scored = []

    for index, sentence in enumerate(sentences):
        sentence_words = re.findall(
            r"\b[a-zA-Z]{2,}\b",
            sentence.lower(),
        )

        useful_words = [word for word in sentence_words if word not in STOP_WORDS]

        if not useful_words:
            score = 0.0
        else:
            score = sum(normalized.get(word, 0.0) for word in useful_words) / len(
                useful_words
            )

        scored.append((score, index, sentence))

    selected = sorted(
        scored,
        key=lambda item: item[0],
        reverse=True,
    )[:max_sentences]

    # Preserve the original sentence order.
    selected.sort(key=lambda item: item[1])

    return " ".join(sentence for _, _, sentence in selected)

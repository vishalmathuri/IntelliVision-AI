# tests/unit/test_nlp.py

from app.pipelines.nlp.cleaner import clean_text
from app.pipelines.nlp.ner import extract_entities
from app.pipelines.nlp.summarizer import summarize_text


def test_clean_text_normalizes_whitespace():
    raw = "Hello    world.\r\n\r\n\r\nThis is a test."
    result = clean_text(raw)

    assert result == "Hello world.\n\nThis is a test."


def test_clean_text_removes_null_characters():
    result = clean_text("Hello\x00World")
    assert result == "Hello World"


def test_summarizer_returns_text():
    text = (
        "Artificial intelligence is changing technology. "
        "Machine learning helps computers learn from data. "
        "Natural language processing helps computers understand text. "
        "Document intelligence can extract useful information. "
        "AI systems can summarize long documents."
    )

    summary = summarize_text(text, max_sentences=2)

    assert summary
    assert len(summary) <= len(text)


def test_summarizer_empty_text():
    assert summarize_text("") == ""


def test_summarizer_rejects_invalid_sentence_count():
    import pytest

    with pytest.raises(ValueError):
        summarize_text("Some text.", max_sentences=0)


def test_ner_extracts_entities():
    text = (
        "Satya Nadella is the CEO of Microsoft. "
        "Microsoft is based in Redmond, Washington."
    )

    entities = extract_entities(text)

    assert entities
    labels = {entity["label"] for entity in entities}

    assert "PERSON" in labels
    assert "ORG" in labels

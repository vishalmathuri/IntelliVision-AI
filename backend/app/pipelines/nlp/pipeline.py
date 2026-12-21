# app/pipelines/nlp/pipeline.py

from app.pipelines.nlp.cleaner import clean_text
from app.pipelines.nlp.ner import extract_entities
from app.pipelines.nlp.summarizer import summarize_text


def analyze_text(text: str) -> dict:
    """Run cleaning, summarization, and entity recognition."""
    cleaned = clean_text(text)

    if not cleaned:
        raise ValueError("The extracted text is empty.")

    summary = summarize_text(cleaned)
    entities = extract_entities(cleaned)

    return {
        "cleaned_text": cleaned,
        "summary": summary,
        "entities": entities,
        "character_count": len(cleaned),
        "word_count": len(cleaned.split()),
    }

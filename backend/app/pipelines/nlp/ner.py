# app/pipelines/nlp/ner.py

from functools import lru_cache

import spacy


@lru_cache(maxsize=1)
def get_nlp():
    """Load the English NLP model once per application process."""
    return spacy.load("en_core_web_sm")


def extract_entities(text: str) -> list[dict[str, str]]:
    """Extract named entities and their labels."""
    nlp = get_nlp()
    doc = nlp(text)

    entities = []

    for entity in doc.ents:
        entities.append(
            {
                "text": entity.text,
                "label": entity.label_,
                "description": spacy.explain(entity.label_) or "",
            }
        )

    return entities

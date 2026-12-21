# app/pipelines/extraction/docx_extractor.py

from pathlib import Path

from docx import Document


def extract_docx(path: Path) -> tuple[str, int]:
    """Extract paragraphs and tables from a DOCX file."""
    document = Document(path)
    sections: list[str] = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()
        if text:
            sections.append(text)

    for table in document.tables:
        for row in table.rows:
            cells = [cell.text.strip().replace("\n", " ") for cell in row.cells]
            sections.append(" | ".join(cells))

    return "\n".join(sections), 1

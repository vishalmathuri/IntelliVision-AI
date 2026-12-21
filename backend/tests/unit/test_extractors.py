# tests/unit/test_extractors.py

from pathlib import Path

import fitz
import pandas as pd
from docx import Document

from app.pipelines.extraction.dispatcher import extract_document


def test_extract_pdf(tmp_path: Path):
    path = tmp_path / "sample.pdf"

    pdf = fitz.open()
    page = pdf.new_page()
    page.insert_text(
        (72, 72),
        "IntelliVision AI PDF extraction test.",
    )
    pdf.save(path)
    pdf.close()

    text, count, method = extract_document(path)

    assert "IntelliVision AI" in text
    assert count == 1
    assert method == "pdf_text_and_ocr"


def test_extract_docx(tmp_path: Path):
    path = tmp_path / "sample.docx"

    document = Document()
    document.add_paragraph("IntelliVision AI DOCX extraction test.")

    table = document.add_table(rows=1, cols=2)
    table.cell(0, 0).text = "Name"
    table.cell(0, 1).text = "Vishal"

    document.save(path)

    text, count, method = extract_document(path)

    assert "IntelliVision AI" in text
    assert "Vishal" in text
    assert count == 1
    assert method == "docx"


def test_extract_csv(tmp_path: Path):
    path = tmp_path / "sample.csv"

    dataframe = pd.DataFrame(
        {
            "name": ["Vishal", "Alex"],
            "role": ["Developer", "Engineer"],
        }
    )
    dataframe.to_csv(path, index=False)

    text, count, method = extract_document(path)

    assert "Vishal" in text
    assert "Developer" in text
    assert count == 2
    assert method == "csv"


def test_unsupported_extension(tmp_path: Path):
    import pytest

    path = tmp_path / "sample.txt"
    path.write_text("Unsupported file")

    with pytest.raises(ValueError):
        extract_document(path)

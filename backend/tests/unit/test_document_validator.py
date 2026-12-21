import pytest
from PIL import Image

from app.services.document_validator import (
    DocumentValidationError,
    validate_document_file,
)


def test_valid_pdf(tmp_path):
    file_path = tmp_path / "sample.pdf"
    file_path.write_bytes(b"%PDF-1.7\nsample content")

    result = validate_document_file(file_path, ".pdf")

    assert result == "application/pdf"


def test_invalid_pdf(tmp_path):
    file_path = tmp_path / "invalid.pdf"
    file_path.write_bytes(b"not a pdf")

    with pytest.raises(DocumentValidationError):
        validate_document_file(file_path, ".pdf")


def test_valid_csv(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text(
        "name,age\nAlice,25\nBob,30\n",
        encoding="utf-8",
    )

    result = validate_document_file(file_path, ".csv")

    assert result == "text/csv"


def test_invalid_csv_encoding(tmp_path):
    file_path = tmp_path / "invalid.csv"
    file_path.write_bytes(b"\xff\xfe\xff")

    with pytest.raises(DocumentValidationError):
        validate_document_file(file_path, ".csv")


def test_valid_png(tmp_path):
    file_path = tmp_path / "sample.png"

    image = Image.new("RGB", (100, 100))
    image.save(file_path, format="PNG")

    result = validate_document_file(file_path, ".png")

    assert result == "image/png"


def test_invalid_image(tmp_path):
    file_path = tmp_path / "invalid.png"
    file_path.write_bytes(b"not an image")

    with pytest.raises(DocumentValidationError):
        validate_document_file(file_path, ".png")


def test_valid_docx(tmp_path):
    import zipfile

    file_path = tmp_path / "sample.docx"

    with zipfile.ZipFile(file_path, "w") as archive:
        archive.writestr("[Content_Types].xml", "<Types/>")
        archive.writestr("word/document.xml", "<document/>")

    result = validate_document_file(file_path, ".docx")

    assert result.startswith("application/vnd.openxmlformats-officedocument")


def test_empty_file_rejected(tmp_path):
    file_path = tmp_path / "empty.pdf"
    file_path.write_bytes(b"")

    with pytest.raises(DocumentValidationError):
        validate_document_file(file_path, ".pdf")

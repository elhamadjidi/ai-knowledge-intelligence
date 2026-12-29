
from io import BytesIO

from fastapi.testclient import TestClient
from pypdf import PdfWriter

from app.main import app

client = TestClient(app) #a pretend browser. You don't need to start Uvicorn.


def create_test_pdf():
    """Create a valid PDF in memory for testing."""
    pdf_buffer = BytesIO()

    writer = PdfWriter()
    writer.add_blank_page(width=612, height=792)
    writer.write(pdf_buffer)

    pdf_buffer.seek(0)
    return pdf_buffer.read()


def test_upload_valid_pdf():
    """A valid PDF should be accepted."""

    pdf_content = create_test_pdf() #builds a PDF in memory, so no real file is needed

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "test.pdf",
                pdf_content,
                "application/pdf"
            ) #sends the file: ("name", contents, "type").
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["filename"] == "test.pdf"
    assert data["pages"] == 1
    assert "character_count" in data
    assert "extracted_text" in data


def test_upload_non_pdf():
    """A non-PDF file should be rejected."""

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "test.txt",
                b"This is a text file.",  #means raw bytes, which is what files are made of
                "text/plain"
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Only PDF files are supported."


def test_upload_empty_file():
    """An empty file should be rejected."""

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf"
            )
        },
    )

    assert response.status_code == 400 #means "this must be true". If it isn't, the test fails.
    assert response.json()["detail"] == "Uploaded file is empty."


def test_upload_oversized_pdf():
    """A PDF larger than 10 MB should be rejected."""

    oversized_content = b"%PDF-" + b"x" * (10 * 1024 * 1024)

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "large.pdf",
                oversized_content,
                "application/pdf"
            )
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == "File exceeds the 10 MB limit."


def test_upload_corrupted_pdf():
    """A corrupted PDF should be rejected."""

    response = client.post(
        "/documents/upload",
        files={
            "file": (
                "corrupted.pdf",
                b"This is not a valid PDF document.",
                "application/pdf"
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Could not read the uploaded PDF."

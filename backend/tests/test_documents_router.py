import io

from fastapi.testclient import TestClient
from pypdf import PdfWriter

from app.main import app
from app.routers import documents

# TestClient sends requests straight to our app, without starting a server.
# The lifespan does not run, so the real database is never created or touched
client = TestClient(app)


def test_a_file_that_is_not_a_pdf_is_refused():
    # Prepare: the content of a text file (b"..." means bytes, what a file contains)
    text_content = b"This is a text file, not a PDF."

    # Code to test: upload it in the "pdf" field, with a name ending in .pdf
    response = client.post("/documents", files={"pdf": ("notes.pdf", text_content)})

    # Check: refused with a clear message
    assert response.status_code == 400
    assert response.json() == {"detail": "This file is not a PDF."}


def test_a_pdf_without_text_is_refused():
    # Prepare: a PDF with one blank page, written in memory instead of on the disk
    pdf_in_memory = io.BytesIO()
    writer = PdfWriter()
    writer.add_blank_page(width=200, height=200)
    writer.write(pdf_in_memory)
    pdf_content = pdf_in_memory.getvalue()

    # Code to test: upload it
    response = client.post("/documents", files={"pdf": ("blank.pdf", pdf_content)})

    # Check: refused with a clear message
    assert response.status_code == 400
    assert response.json() == {"detail": "This PDF has no text to read. It may be scanned images."}


def test_ollama_not_running_gives_a_clear_message(monkeypatch):
    # Prepare: a fake read_pages that returns one page with enough words (15 or more)
    def fake_read_pages(pdf_file):
        text = "Cloud computing gives access to servers, storage and software over the internet, when you need them."
        return [{"page_number": 1, "text": text}]

    # Prepare: a fake embed_texts that fails like the ollama package when Ollama is off
    def fake_embed_texts(texts):
        raise ConnectionError("Failed to connect to Ollama")

    # Prepare: documents.py has its own copy of these two names, so we replace them there
    monkeypatch.setattr(documents, "read_pages", fake_read_pages)
    monkeypatch.setattr(documents, "embed_texts", fake_embed_texts)

    # Code to test: upload any file (fake_read_pages does not read it)
    response = client.post("/documents", files={"pdf": ("course.pdf", b"any content")})

    # Check: a clear message instead of "Internal Server Error"
    assert response.status_code == 503
    assert response.json() == {"detail": "Ollama is not running. Start Ollama and try again."}


def test_database_error_gives_a_clear_message(monkeypatch, tmp_path):
    # Prepare: make documents.py use a database in a folder that does not exist
    missing_database_path = tmp_path / "missing_folder" / "klaro.db"
    monkeypatch.setattr(documents, "DATABASE_PATH", missing_database_path)

    # Code to test: ask for the list of documents
    response = client.get("/documents")

    # Check: the reason is in the message
    assert response.status_code == 500
    assert response.json() == {"detail": "Database error: unable to open database file"}

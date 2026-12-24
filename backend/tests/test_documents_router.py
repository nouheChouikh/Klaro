import io

from fastapi.testclient import TestClient
from pypdf import PdfWriter

from app.database.connection import open_connection
from app.database.document_queries import load_chunks
from app.database.tables import create_tables
from app.main import app
from app.routers import documents

# TestClient sends requests straight to our app, without starting a server.
# The lifespan does not run, so the real database is never created or touched
# a test that needs the database must replace DATABASE_PATH with a temporary one
client = TestClient(app)


# A fake read_pages, used by two tests: one page with enough words (15 or more)
def fake_read_pages(pdf_file):
    text = "Cloud computing gives access to servers, storage and software over the internet, when you need them."
    return [{"page_number": 1, "text": text}]


def test_an_uploaded_document_is_saved_and_appears_in_the_list(monkeypatch, tmp_path):
    # Prepare: a new database in a temporary folder, with empty tables
    database_path = tmp_path / "klaro.db"
    connection = open_connection(database_path)
    create_tables(connection)
    connection.close()

    # Prepare: a fake embed_texts that returns one invented embedding per text
    def fake_embed_texts(texts):
        return [[0.1, 0.2] for text in texts]

    # Prepare: an empty folder for the PDFs, in the temporary folder
    pdf_folder = tmp_path / "pdfs"
    pdf_folder.mkdir()

    # Prepare: make documents.py use the temporary database and PDF folder, and the two fakes
    monkeypatch.setattr(documents, "DATABASE_PATH", database_path)
    monkeypatch.setattr(documents, "PDF_FOLDER", pdf_folder)
    monkeypatch.setattr(documents, "read_pages", fake_read_pages)
    monkeypatch.setattr(documents, "embed_texts", fake_embed_texts)

    # Code to test: upload a document, then ask for the list
    upload_response = client.post("/documents", files={"pdf": ("course.pdf", b"any content")})
    list_response = client.get("/documents")

    # Check: the upload worked, and the document is in the list
    assert upload_response.status_code == 200
    assert upload_response.json() == {"id": 1, "name": "course.pdf"}
    assert list_response.json() == [{"id": 1, "name": "course.pdf"}]
    # Check: the PDF itself was kept, under the document's id, with all its bytes
    assert (pdf_folder / "1.pdf").read_bytes() == b"any content"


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


def test_a_saved_pdf_is_sent_back(monkeypatch, tmp_path):
    # Prepare: the saved PDF of document 3, in a temporary folder
    pdf_content = b"%PDF- any content"
    (tmp_path / "3.pdf").write_bytes(pdf_content)
    monkeypatch.setattr(documents, "PDF_FOLDER", tmp_path)

    # Code to test: ask for the PDF of document 3
    response = client.get("/documents/3/pdf")

    # Check: the same bytes, sent as a PDF, so the browser shows it in its viewer
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content == pdf_content


def test_a_missing_pdf_gives_a_clear_message(monkeypatch, tmp_path):
    # Prepare: an empty temporary folder, so no PDF was saved
    monkeypatch.setattr(documents, "PDF_FOLDER", tmp_path)

    # Code to test: ask for the PDF of document 3
    response = client.get("/documents/3/pdf")

    # Check: refused with a clear message
    assert response.status_code == 404
    assert response.json() == {"detail": "The PDF of this document was not saved. Upload it again."}


def test_a_deleted_document_is_removed_everywhere(monkeypatch, tmp_path):
    # Prepare: a new database and an empty PDF folder, in a temporary folder
    database_path = tmp_path / "klaro.db"
    connection = open_connection(database_path)
    create_tables(connection)
    connection.close()
    pdf_folder = tmp_path / "pdfs"
    pdf_folder.mkdir()

    # Prepare: a fake embed_texts that returns one invented embedding per text
    def fake_embed_texts(texts):
        return [[0.1, 0.2] for text in texts]

    # Prepare: make documents.py use the temporary database and PDF folder, and the two fakes
    monkeypatch.setattr(documents, "DATABASE_PATH", database_path)
    monkeypatch.setattr(documents, "PDF_FOLDER", pdf_folder)
    monkeypatch.setattr(documents, "read_pages", fake_read_pages)
    monkeypatch.setattr(documents, "embed_texts", fake_embed_texts)

    # Prepare: upload one document, so there is something to delete
    client.post("/documents", files={"pdf": ("course.pdf", b"any content")})

    # Code to test: delete document 1
    response = client.delete("/documents/1")

    # Check: deleted, and gone from the list, from the chunks and from the PDF folder
    assert response.status_code == 204
    assert client.get("/documents").json() == []
    connection = open_connection(database_path)
    assert load_chunks(connection, 1) == []
    connection.close()
    assert not (pdf_folder / "1.pdf").exists()


def test_deleting_a_document_that_does_not_exist_gives_a_clear_message(monkeypatch, tmp_path):
    # Prepare: a new database with empty tables, in a temporary folder
    database_path = tmp_path / "klaro.db"
    connection = open_connection(database_path)
    create_tables(connection)
    connection.close()
    monkeypatch.setattr(documents, "DATABASE_PATH", database_path)

    # Code to test: delete document 3, which was never uploaded
    response = client.delete("/documents/3")

    # Check: refused with a clear message
    assert response.status_code == 404
    assert response.json() == {"detail": "This document does not exist."}

from fastapi.testclient import TestClient

from app import main
from app.routers import documents


def test_the_database_and_the_pdf_folder_are_created_when_the_server_starts(monkeypatch, tmp_path):
    # Prepare: like on a new computer, the data folder, the database and the PDF folder do not exist yet
    database_path = tmp_path / "data" / "klaro.db"
    pdf_folder = tmp_path / "data" / "pdfs"
    monkeypatch.setattr(main, "DATABASE_PATH", database_path)
    monkeypatch.setattr(main, "PDF_FOLDER", pdf_folder)
    monkeypatch.setattr(documents, "DATABASE_PATH", database_path)

    # Code to test: "with" starts the app, so the lifespan runs. Then ask for the list
    with TestClient(main.app) as client:
        response = client.get("/documents")

    # Check: the tables exist, so we get an empty list and not a database error
    assert response.status_code == 200
    assert response.json() == []
    # Check: the PDF folder was created too
    assert pdf_folder.is_dir()

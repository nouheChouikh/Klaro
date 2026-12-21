from fastapi.testclient import TestClient

from app import main
from app.routers import documents


def test_the_database_is_created_when_the_server_starts(monkeypatch, tmp_path):
    # Prepare: like on a new computer, the data folder and the database do not exist yet
    database_path = tmp_path / "data" / "klaro.db"
    monkeypatch.setattr(main, "DATABASE_PATH", database_path)
    monkeypatch.setattr(documents, "DATABASE_PATH", database_path)

    # Code to test: "with" starts the app, so the lifespan runs. Then ask for the list
    with TestClient(main.app) as client:
        response = client.get("/documents")

    # Check: the tables exist, so we get an empty list and not a database error
    assert response.status_code == 200
    assert response.json() == []

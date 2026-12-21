from fastapi.testclient import TestClient

from app.database.connection import open_connection
from app.database.document_queries import save_document
from app.database.tables import create_tables
from app.main import app
from app.routers import questions

# TestClient sends requests straight to our app, without starting a server
client = TestClient(app)


def test_a_question_is_answered_from_the_selected_document(monkeypatch, tmp_path):
    # Prepare: a temporary database with two documents, one chunk each
    cooking_text = "Bake the cake for 30 minutes."
    cloud_text = "A private cloud belongs to one company."
    cooking_chunks = [{"page_number": 8, "text": cooking_text}]
    cloud_chunks = [{"page_number": 3, "text": cloud_text}]
    embeddings = [[0.1, 0.2]]
    database_path = tmp_path / "klaro.db"
    connection = open_connection(database_path)
    create_tables(connection)
    save_document(connection, "cooking.pdf", cooking_chunks, embeddings)
    cloud_document_id = save_document(connection, "cloud.pdf", cloud_chunks, embeddings)
    connection.close()

    # Prepare: a fake embed_texts that returns one invented embedding per text
    def fake_embed_texts(texts):
        return [[0.1, 0.2] for text in texts]

    # Prepare: a fake model that keeps the prompt it receives and returns an invented answer
    received_prompts = []
    model_answer = {"answer": "It belongs to one company.", "pages": [3]}

    def fake_generate_answer(prompt):
        received_prompts.append(prompt)
        return model_answer

    # Prepare: make questions.py use the temporary database and the two fakes
    monkeypatch.setattr(questions, "DATABASE_PATH", database_path)
    monkeypatch.setattr(questions, "embed_texts", fake_embed_texts)
    monkeypatch.setattr(questions, "generate_answer", fake_generate_answer)

    # Code to test: ask a question about the cloud document
    question_request = {"document_id": cloud_document_id, "question": "What is a private cloud?"}
    response = client.post("/questions", json=question_request)

    # Check: the model received the text of the cloud document only
    assert cloud_text in received_prompts[0]
    assert cooking_text not in received_prompts[0]

    # Check: the reply has the answer and its pages
    assert response.status_code == 200
    assert response.json() == model_answer

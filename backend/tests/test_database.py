import sqlite3

import numpy as np
import pytest

from app.database.connection import open_connection
from app.database.document_queries import load_chunks, save_document
from app.database.tables import create_tables


def test_documents_are_kept_after_a_restart(tmp_path):
    # Prepare: save one document, then close the database
    database_path = tmp_path / "test.db"
    connection = open_connection(database_path)
    create_tables(connection)
    connection.execute("INSERT INTO documents (name) VALUES ('cloud.pdf')")
    connection.commit()
    connection.close()

    # Code to test: start again with the same file
    connection = open_connection(database_path)
    create_tables(connection)

    # Check: the document is still there
    documents = connection.execute("SELECT name FROM documents").fetchall()
    connection.close()
    assert documents == [("cloud.pdf",)]


def test_chunk_without_document_is_refused():
    # Prepare: an empty database in memory
    connection = open_connection(":memory:")
    create_tables(connection)

    # Code to test and check: document 99 does not exist
    with pytest.raises(sqlite3.IntegrityError):
        connection.execute(
            "INSERT INTO chunks (document_id, page_number, text, embedding) "
            "VALUES (99, 1, 'hello', x'00')"
        )


def test_chunks_are_saved_in_course_order_with_their_embeddings():
    # Prepare: two chunks of the same page, with short invented embeddings
    connection = open_connection(":memory:")
    create_tables(connection)
    chunks = [
        {"page_number": 5, "text": "first part of page 5"},
        {"page_number": 5, "text": "second part of page 5"},
    ]
    embeddings = [[0.5, 0.25], [1.0, -2.0]]

    # Code to test: save the document with its chunks
    save_document(connection, "cloud.pdf", chunks, embeddings)

    # Check: the ids follow the course order
    rows = connection.execute("SELECT id, text FROM chunks ORDER BY id").fetchall()
    assert rows == [(1, "first part of page 5"), (2, "second part of page 5")]

    # Check: each embedding comes back unchanged
    saved_embeddings = []
    for (embedding_bytes,) in connection.execute("SELECT embedding FROM chunks ORDER BY id"):
        embedding = np.frombuffer(embedding_bytes, dtype=np.float32)
        saved_embeddings.append(embedding.tolist())
    assert saved_embeddings == embeddings


def test_nothing_is_saved_if_an_embedding_is_missing():
    # Prepare: two chunks, but only one embedding
    connection = open_connection(":memory:")
    create_tables(connection)
    chunks = [
        {"page_number": 1, "text": "first chunk"},
        {"page_number": 2, "text": "second chunk"},
    ]
    embeddings = [[0.5, 0.25]]

    # Code to test: saving must give an error
    with pytest.raises(ValueError):
        save_document(connection, "cloud.pdf", chunks, embeddings)

    # Check: the document and the first chunk were not kept
    documents = connection.execute("SELECT * FROM documents").fetchall()
    saved_chunks = connection.execute("SELECT * FROM chunks").fetchall()
    assert documents == []
    assert saved_chunks == []


def test_only_the_chunks_of_the_selected_document_are_loaded():
    # Prepare: two documents with one chunk each
    connection = open_connection(":memory:")
    create_tables(connection)
    cloud_chunks = [{"page_number": 2, "text": "cloud text"}]
    machine_learning_chunks = [{"page_number": 7, "text": "machine learning text"}]
    cloud_doc_id = save_document(connection, "cloud.pdf", cloud_chunks, [[0.5, 0.25]])
    save_document(connection, "machine_learning.pdf", machine_learning_chunks, [[1.0, -2.0]])

    # Code to test: load the chunks of cloud.pdf
    chunks = load_chunks(connection, cloud_doc_id)

    # Check: only the cloud chunk is loaded, with its page and its embedding
    assert len(chunks) == 1
    assert chunks[0]["text"] == "cloud text"
    assert chunks[0]["page_number"] == 2
    assert chunks[0]["embedding"].tolist() == [0.5, 0.25]

import sqlite3

import pytest

from app.database.connection import open_connection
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

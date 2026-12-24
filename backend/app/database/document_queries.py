import numpy as np


def save_document(connection, name, chunks, embeddings):
    """Save one document with its chunks, in course order. Return the document id."""
    # "with connection" saves everything at the end, or nothing if an error happens
    with connection:
        cursor = connection.execute("INSERT INTO documents (name) VALUES (?)", (name,))
        document_id = cursor.lastrowid
        # strict=True gives an error if a chunk has no embedding
        for chunk, embedding in zip(chunks, embeddings, strict=True):
            save_chunk(connection, document_id, chunk, embedding)
    return document_id


def save_chunk(connection, document_id, chunk, embedding):
    """Save one chunk with its embedding."""
    # float32 uses 4 bytes per number, so 1,024 numbers take about 4 KB
    embedding_bytes = np.array(embedding, dtype=np.float32).tobytes()
    connection.execute(
        "INSERT INTO chunks (document_id, page_number, text, embedding) VALUES (?, ?, ?, ?)",
        (document_id, chunk["page_number"], chunk["text"], embedding_bytes),
    )


def load_documents(connection):
    """Return all the documents, oldest first."""
    rows = connection.execute("SELECT id, name FROM documents ORDER BY id")
    documents = []
    for document_id, name in rows:
        document = {"id": document_id, "name": name}
        documents.append(document)
    return documents


def delete_document(connection, document_id):
    """Delete one document and its chunks. Return False when there was no such document."""
    # "with connection": both deletions are saved together, or none if an error happens
    with connection:
        # The chunks first: they point to the document (REFERENCES), and SQLite refuses
        # to delete a document that chunks still point to
        connection.execute("DELETE FROM chunks WHERE document_id = ?", (document_id,))
        cursor = connection.execute("DELETE FROM documents WHERE id = ?", (document_id,))
    # rowcount: how many rows the last command deleted, 1 for a document that existed, else 0
    return cursor.rowcount == 1


def load_chunks(connection, document_id):
    """Return the chunks of one document, in course order."""
    rows = connection.execute(
        "SELECT id, page_number, text, embedding FROM chunks WHERE document_id = ? ORDER BY id",
        (document_id,),
    )
    chunks = []
    for chunk_id, page_number, text, embedding_bytes in rows:
        # The opposite of tobytes: turn the raw bytes back into numbers
        embedding = np.frombuffer(embedding_bytes, dtype=np.float32)
        chunk = {"id": chunk_id, "page_number": page_number, "text": text, "embedding": embedding}
        chunks.append(chunk)
    return chunks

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

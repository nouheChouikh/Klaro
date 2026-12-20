from app.rag.search import find_closest_chunks


def test_closest_chunks_are_returned_in_course_order():
    # Prepare: 7 chunks with short invented embeddings.
    # The question is [1.0, 0.0], so a chunk is close if its first number is high
    question_embedding = [1.0, 0.0]
    chunks = [
        {"id": 1, "embedding": [0.1, 0.9]},
        {"id": 2, "embedding": [0.7, 0.3]},
        {"id": 3, "embedding": [0.9, 0.1]},
        {"id": 4, "embedding": [0.2, 0.8]},
        {"id": 5, "embedding": [0.6, 0.4]},
        {"id": 6, "embedding": [1.0, 0.0]},
        {"id": 7, "embedding": [0.8, 0.2]},
    ]

    # Code to test: find the 5 closest chunks
    closest_chunks = find_closest_chunks(question_embedding, chunks)

    # Check: chunks 1 and 4 are the farthest, and the others are sorted by id
    closest_ids = [chunk["id"] for chunk in closest_chunks]
    assert closest_ids == [2, 3, 5, 6, 7]

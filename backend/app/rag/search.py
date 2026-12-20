import numpy as np

# Why 5: the model has room for 4,096 tokens, for the prompt and the answer together.
# A full chunk takes up to about 385 tokens, so 5 chunks take about 1,925.
# That leaves about 2,171 tokens for the instructions, the question and the answer.
# 5 is a starting point: we must check it with real questions.
CHUNKS_PER_QUESTION = 5


def get_similarity(chunk):
    return chunk["similarity"]


def get_id(chunk):
    return chunk["id"]


def find_closest_chunks(question_embedding, chunks):
    """Return the chunks closest to the question, in course order."""
    for chunk in chunks:
        # The higher the number, the closer the meanings
        chunk["similarity"] = np.dot(question_embedding, chunk["embedding"])
    chunks_by_similarity = sorted(chunks, key=get_similarity, reverse=True)
    closest_chunks = chunks_by_similarity[:CHUNKS_PER_QUESTION]
    return sorted(closest_chunks, key=get_id)

import ollama

EMBEDDING_MODEL = "bge-m3"


def embed_texts(texts):
    """Return one embedding for each text, in the same order."""
    response = ollama.embed(model=EMBEDDING_MODEL, input=texts)
    return response["embeddings"]

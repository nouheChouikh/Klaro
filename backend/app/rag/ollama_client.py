import json

import ollama

EMBEDDING_MODEL = "bge-m3"
TEXTS_PER_CALL = 32
ANSWER_MODEL = "llama3.2:3b"

# The fixed format: Ollama only lets the model write JSON with these two fields
ANSWER_FORMAT = {
    "type": "object",
    "properties": {
        "answer": {"type": "string"},
        "pages": {"type": "array", "items": {"type": "integer"}},
    },
    "required": ["answer", "pages"],
}


def embed_texts(texts):
    """Return one embedding for each text, in the same order.

    The Ollama server accepts any number of texts and opens connections to the
    Ollama engine all at once. But on Windows only 200 connections can wait
    (the engine asks Windows for 512), so a very large call fails.
    That is why we send the texts in small groups.
    """
    embeddings = []
    for start in range(0, len(texts), TEXTS_PER_CALL):
        end = start + TEXTS_PER_CALL
        response = ollama.embed(model=EMBEDDING_MODEL, input=texts[start:end])
        embeddings.extend(response["embeddings"])
    return embeddings


def generate_answer(prompt):
    """Send the prompt to the model and return its answer and the pages it used."""
    response = ollama.generate(model=ANSWER_MODEL, prompt=prompt, format=ANSWER_FORMAT)
    # The model writes JSON as text, json.loads turns it into a dictionary
    return json.loads(response["response"])

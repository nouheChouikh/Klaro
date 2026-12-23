import json

import ollama

EMBEDDING_MODEL = "bge-m3"
TEXTS_PER_CALL = 32
REPLY_MODEL = "llama3.2:3b"
# How random the LLM's word choice is. At 0 it always picks its most likely next word,
# so the same question practically always gets the same reply.
# Without this setting, Ollama uses 0.8: made for chat, where variety sounds natural.
# For a course we want the same faithful reply, and an evaluation that does not move by chance
REPLY_TEMPERATURE = 0

# The reply's fixed format: Ollama only lets the LLM write JSON with these two fields.
# "answer" is the text the LLM writes, "pages" is the list of pages it cites
REPLY_FORMAT = {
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


def generate_reply(prompt):
    """Send the prompt to the LLM and return its reply: the answer and the pages it cites."""
    response = ollama.generate(
        model=REPLY_MODEL,
        prompt=prompt,
        format=REPLY_FORMAT,
        options={"temperature": REPLY_TEMPERATURE},
    )
    # The LLM writes the reply as JSON text, json.loads turns it into a dictionary
    return json.loads(response["response"])

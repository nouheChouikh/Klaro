from app.rag import ollama_client


# monkeypatch is a pytest tool: it replaces something during one test,
# then puts the original back
def test_texts_are_sent_in_small_groups(monkeypatch):
    # Prepare: this list will remember how many texts each call received
    call_sizes = []

    # Prepare: a fake version of ollama.embed, so the test works without Ollama.
    # It returns one invented embedding per text: "5" becomes [5.0]
    def fake_embed(model, input):
        call_sizes.append(len(input))
        fake_embeddings = [[float(text)] for text in input]
        return {"embeddings": fake_embeddings}

    # Prepare: when our code calls ollama.embed, run fake_embed instead
    monkeypatch.setattr(ollama_client.ollama, "embed", fake_embed)

    # Prepare: 70 texts: "0", "1", ... "69"
    texts = [str(number) for number in range(70)]

    # Code to test: ask for 70 embeddings
    embeddings = ollama_client.embed_texts(texts)

    # Check: 70 texts were sent in three calls
    assert call_sizes == [32, 32, 6]

    # Check: the embeddings are in the same order as the texts
    expected_embeddings = [[float(number)] for number in range(70)]
    assert embeddings == expected_embeddings

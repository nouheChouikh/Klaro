from app.rag.prompt import build_prompt


def test_prompt_has_the_pages_the_chunks_in_course_order_and_the_question():
    # Prepare: a question and two invented chunks, already in course order
    question = "What is the cloud?"
    chunks = [
        {"page_number": 3, "text": "The cloud is a set of remote servers."},
        {"page_number": 5, "text": "A cloud can be public or private."},
    ]

    # Code to test: build the prompt
    prompt = build_prompt(question, chunks)

    # Check: each chunk comes right after its page label
    first_extract = "[Page 3]\nThe cloud is a set of remote servers."
    second_extract = "[Page 5]\nA cloud can be public or private."
    assert first_extract in prompt
    assert second_extract in prompt
    # Check: the chunks keep the course order (.index gives the position in the text)
    assert prompt.index(first_extract) < prompt.index(second_extract)
    # Check: the question is at the end
    assert prompt.endswith("Question: What is the cloud?")

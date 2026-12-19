from app.rag.chunker import make_chunks, split_page


def test_short_pages_are_ignored():
    # Prepare: a title page and a page with enough text
    title_page = {"page_number": 1, "text": "Cloud course"}
    course_page = {"page_number": 2, "text": "word " * 50}

    # Code to test: call make_chunks
    chunks = make_chunks([title_page, course_page])

    # Check: only page 2 is kept, with its real page number
    kept_page_numbers = [chunk["page_number"] for chunk in chunks]
    assert kept_page_numbers == [2]


def test_long_page_is_split_with_overlap():
    # Prepare: a page with 350 different words: "0", "1", ... "349"
    words = [str(number) for number in range(350)]
    long_page = {"page_number": 60, "text": " ".join(words)}

    # Code to test: call split_page
    chunks = split_page(long_page)

    # Check: two chunks from page 60, and the second repeats 40 words
    assert len(chunks) == 2
    assert chunks[0]["text"].split() == words[0:200]
    assert chunks[1]["text"].split() == words[160:350]
    assert chunks[0]["page_number"] == 60
    assert chunks[1]["page_number"] == 60

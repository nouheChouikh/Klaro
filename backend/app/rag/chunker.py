MIN_PAGE_WORDS = 15
CHUNK_SIZE_WORDS = 200
OVERLAP_WORDS = 40


# We cut each page into pieces of CHUNK_SIZE_WORDS words, and each piece 
# repeats the last OVERLAP_WORDS words of the previous one. (input: dict ; output: list of dicts)
def split_page(page):
    """Cut one page into chunks that overlap."""
    words = page['text'].split()

    page_chunks = []
    start = 0
        
    while start < len(words):
        end = start + CHUNK_SIZE_WORDS
        chunk_text = " ".join(words[start:end])
        chunk = {"page_number": page["page_number"], "text": chunk_text}
        page_chunks.append(chunk)
        if end >= len(words):
            break
        start = end - OVERLAP_WORDS
    return page_chunks


def make_chunks(pages):
    """Returns the chunks of all pages, without the pages that have too little text."""
    chunks = []
    for page in pages:
        word_count = len(page["text"].split())
        if word_count >= MIN_PAGE_WORDS:
            page_chunks = split_page(page)
            chunks.extend(page_chunks)
    return chunks


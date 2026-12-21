# The model only knows the course through the extracts we give it.
# The last line asks for the pages it used, so we can show them under the answer.
# "answer" and "pages" are the two fields of ANSWER_FORMAT in ollama_client.py
INSTRUCTIONS = """You answer questions about a course.
Use only the course extracts below.
If the answer is not in the extracts, say that the course does not answer it.
Write your answer in "answer". Write in "pages" the pages you used, each page once."""


def build_prompt(question, chunks):
    """Put the instructions, the chunks and the question in one text."""
    extracts = []
    for chunk in chunks:
        # The page label is how the model knows which page each extract comes from
        extract = f"[Page {chunk['page_number']}]\n{chunk['text']}"
        extracts.append(extract)
    course_text = "\n\n".join(extracts)
    return f"{INSTRUCTIONS}\n\nCourse extracts:\n{course_text}\n\nQuestion: {question}"

# Measures the search: for each test case of the ground truth, is the expected phrase
# in one of the chunks the search returns for its question?
# Run it from the backend folder: .venv\Scripts\python.exe -m evaluation.evaluate_search
# It needs Ollama, with bge-m3 only. It writes its results in reports/search.md

import json
from datetime import datetime
from pathlib import Path

from app.database.connection import open_connection
from app.database.document_queries import load_chunks, save_document
from app.database.tables import create_tables
from app.rag.chunker import CHUNK_SIZE_WORDS, OVERLAP_WORDS, make_chunks
from app.rag.ollama_client import EMBEDDING_MODEL, embed_texts
from app.rag.pdf_reader import read_pages
from app.rag.search import CHUNKS_PER_QUESTION, find_closest_chunks

# This file is in backend/evaluation/, next to the ground truth and the PDF
EVALUATION_FOLDER = Path(__file__).parent
GROUND_TRUTH_PATH = EVALUATION_FOLDER / "ground_truth.json"
REPORT_PATH = EVALUATION_FOLDER / "reports" / "search.md"


def load_ground_truth():
    """Return the PDF's file name and the test cases.

    A test case is one question and where the PDF answers it:
    the expected page and a phrase copied from that page, the expected phrase.
    """
    with open(GROUND_TRUTH_PATH, encoding="utf-8") as ground_truth_file:
        return json.load(ground_truth_file)


def prepare_chunks(pdf_path):
    """Cut and embed the PDF like an upload does, and return its chunks as the app loads them."""
    pages = read_pages(pdf_path)
    chunks = make_chunks(pages)
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_texts(texts)
    # ":memory:" is a database that lives only in memory and disappears when it is closed.
    # Saving then loading through the app's own code gives the chunks the same ids
    # and the same float32 numbers as in the app, so the search picks the same chunks
    connection = open_connection(":memory:")
    create_tables(connection)
    document_id = save_document(connection, pdf_path.name, chunks, embeddings)
    saved_chunks = load_chunks(connection, document_id)
    connection.close()
    return saved_chunks


def search_every_question(test_cases, chunks):
    """Return the closest chunks of each test case's question, in the same order as the test cases."""
    closest_chunks_per_question = []
    for test_case in test_cases:
        # One question at a time, exactly like POST /questions does
        question_embedding = embed_texts([test_case["question"]])[0]
        closest_chunks = find_closest_chunks(question_embedding, chunks)
        closest_chunks_per_question.append(closest_chunks)
    return closest_chunks_per_question


def is_found(expected_phrase, closest_chunks):
    """True if the expected phrase is in one of the closest chunks."""
    for chunk in closest_chunks:
        if expected_phrase in chunk["text"]:
            return True
    return False


def check_every_test_case(test_cases, closest_chunks_per_question):
    """Return, for each test case, its question and whether it passed."""
    results = []
    for index in range(len(test_cases)):
        test_case = test_cases[index]
        closest_chunks = closest_chunks_per_question[index]
        result = {
            "question": test_case["question"],
            "passed": is_found(test_case["expected_phrase"], closest_chunks),
        }
        results.append(result)
    return results


def write_report(pdf_file_name, chunk_count, results):
    """Write the results in a Markdown file, replacing the previous report."""
    rows = []
    failed_question_numbers = []
    for index in range(len(results)):
        result = results[index]
        number = index + 1
        if result["passed"]:
            result_text = "pass"
        else:
            result_text = "FAIL"
            failed_question_numbers.append(str(number))
        row = f"| {number} | {result['question']} | {result_text} |"
        rows.append(row)

    passed_count = len(results) - len(failed_question_numbers)
    percent = round(100 * passed_count / len(results))
    if failed_question_numbers:
        failed_text = "Failed: " + ", ".join(failed_question_numbers)
    else:
        failed_text = "Failed: none"
    # The settings that change the result, so we always know what this report measured.
    # Python joins strings written next to each other into one string
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    settings_text = (
        f"{now} · {pdf_file_name} · {EMBEDDING_MODEL} · "
        f"{chunk_count} chunks of up to {CHUNK_SIZE_WORDS} words, {OVERLAP_WORDS} words overlap · "
        f"{CHUNKS_PER_QUESTION} chunks per question"
    )

    # In Markdown, an empty line separates two paragraphs
    lines = [
        "# Search evaluation",
        "",
        settings_text,
        "",
        f"**{passed_count} of {len(results)} questions pass ({percent}%)**",
        "",
        failed_text,
        "",
        "| # | Question | Result |",
        "|---|---|---|",
    ]
    lines.extend(rows)
    # Create the reports folder the first time, do nothing if it already exists
    REPORT_PATH.parent.mkdir(exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ground_truth = load_ground_truth()
    test_cases = ground_truth["test_cases"]
    pdf_path = EVALUATION_FOLDER / ground_truth["pdf_file_name"]
    chunks = prepare_chunks(pdf_path)
    closest_chunks_per_question = search_every_question(test_cases, chunks)
    results = check_every_test_case(test_cases, closest_chunks_per_question)
    write_report(ground_truth["pdf_file_name"], len(chunks), results)
    print("Report written to", REPORT_PATH)


# Runs main() only when this file is started directly,
# not when evaluate_cited_pages.py imports its functions
if __name__ == "__main__":
    main()

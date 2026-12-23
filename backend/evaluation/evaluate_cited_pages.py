# Measures the cited pages: when the search found the expected phrase, does the LLM cite the expected page?
# It checks the pages only, not the answer the LLM writes.
# Run it from the backend folder: .venv\Scripts\python.exe -m evaluation.evaluate_cited_pages
# It needs Ollama, with bge-m3 and llama3.2:3b. It writes its results in reports/cited_pages.md

from datetime import datetime

from app.rag.chunker import CHUNK_SIZE_WORDS, OVERLAP_WORDS
from app.rag.ollama_client import EMBEDDING_MODEL, REPLY_MODEL, REPLY_TEMPERATURE, generate_reply
from app.rag.prompt import build_prompt
from app.rag.search import CHUNKS_PER_QUESTION
from evaluation.evaluate_search import (
    EVALUATION_FOLDER,
    is_found,
    load_ground_truth,
    prepare_chunks,
    search_every_question,
)

REPORT_PATH = EVALUATION_FOLDER / "reports" / "cited_pages.md"


def get_cited_pages(question, closest_chunks):
    """Ask the LLM the question with its closest chunks, like the app does, and return the pages it cites."""
    prompt = build_prompt(question, closest_chunks)
    reply = generate_reply(prompt)
    return reply["pages"]


def check_every_test_case(test_cases, closest_chunks_per_question):
    """Return, for each test case, its expected page, the pages the LLM cites, and its outcome."""
    results = []
    for index in range(len(test_cases)):
        test_case = test_cases[index]
        closest_chunks = closest_chunks_per_question[index]
        # The LLM only gets a fair test when the search brought it the expected phrase
        if is_found(test_case["expected_phrase"], closest_chunks):
            cited_pages = get_cited_pages(test_case["question"], closest_chunks)
            if test_case["expected_page"] in cited_pages:
                outcome = "pass"
            else:
                outcome = "FAIL"
        else:
            cited_pages = []
            outcome = "not tested"
        result = {
            "question": test_case["question"],
            "expected_page": test_case["expected_page"],
            "cited_pages": cited_pages,
            "outcome": outcome,
        }
        results.append(result)
    return results


def cites_more_than_one_page(cited_pages):
    """True if the LLM cites two different pages or more."""
    # set() keeps each page once, so [21, 21] counts as one page
    different_pages = set(cited_pages)
    return len(different_pages) > 1


def pages_to_text(pages):
    """Turn [7, 10, 11] into "7, 10, 11" for the report."""
    page_texts = [str(page) for page in pages]
    return ", ".join(page_texts)


def question_numbers_to_text(question_numbers):
    """Turn [9, 22] into "9, 22" for the report, or "none" when the list is empty."""
    if not question_numbers:
        return "none"
    number_texts = [str(number) for number in question_numbers]
    return ", ".join(number_texts)


def write_report(pdf_file_name, chunk_count, results):
    """Write the results in a Markdown file, replacing the previous report."""
    rows = []
    failed_question_numbers = []
    not_tested_question_numbers = []
    # An LLM that cites every page would always pass. So we count the passed questions
    # that cite more than one page: a number of questions, not a number of pages
    passes_citing_more_than_one_page_count = 0
    for index in range(len(results)):
        result = results[index]
        number = index + 1
        if result["outcome"] == "FAIL":
            failed_question_numbers.append(number)
        if result["outcome"] == "not tested":
            not_tested_question_numbers.append(number)
        if result["outcome"] == "pass" and cites_more_than_one_page(result["cited_pages"]):
            passes_citing_more_than_one_page_count = passes_citing_more_than_one_page_count + 1
        cited_pages_text = pages_to_text(result["cited_pages"])
        row = f"| {number} | {result['question']} | {result['expected_page']} | {cited_pages_text} | {result['outcome']} |"
        rows.append(row)

    # The score counts only the tested questions: a missed search is not the LLM's fault
    tested_count = len(results) - len(not_tested_question_numbers)
    passed_count = tested_count - len(failed_question_numbers)
    percent = round(100 * passed_count / tested_count)
    # The settings that change the result, so we always know what this report measured
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    settings_text = (
        f"{now} · {pdf_file_name} · {EMBEDDING_MODEL} · "
        f"{chunk_count} chunks of up to {CHUNK_SIZE_WORDS} words, {OVERLAP_WORDS} words overlap · "
        f"{CHUNKS_PER_QUESTION} chunks per question · "
        f"{REPLY_MODEL} at temperature {REPLY_TEMPERATURE}"
    )

    lines = [
        "# Cited pages evaluation",
        "",
        settings_text,
        "",
        f"**{passed_count} of {tested_count} tested questions pass ({percent}%)**",
        "",
        "Failed: " + question_numbers_to_text(failed_question_numbers),
        "",
        "Not tested, the search missed: " + question_numbers_to_text(not_tested_question_numbers),
        "",
        f"Passed questions that cited more than one page: {passes_citing_more_than_one_page_count} of {passed_count}",
        "",
        "| # | Question | Expected page | LLM cited | Result |",
        "|---|---|---|---|---|",
    ]
    lines.extend(rows)
    # Create the reports folder if someone deleted it, do nothing if it exists
    REPORT_PATH.parent.mkdir(exist_ok=True)
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ground_truth = load_ground_truth()
    test_cases = ground_truth["test_cases"]
    pdf_path = EVALUATION_FOLDER / ground_truth["pdf_file_name"]
    # Round 1, with bge-m3 only: the closest chunks of every question
    chunks = prepare_chunks(pdf_path)
    closest_chunks_per_question = search_every_question(test_cases, chunks)
    # Round 2, with llama only: the pages the LLM cites
    results = check_every_test_case(test_cases, closest_chunks_per_question)
    write_report(ground_truth["pdf_file_name"], len(chunks), results)
    print("Report written to", REPORT_PATH)


# Runs main() only when this file is started directly, not when another file imports it
if __name__ == "__main__":
    main()

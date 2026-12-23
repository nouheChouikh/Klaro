# Evaluation

Klaro answers questions about a user's PDF (a course, a contract, a policy) and shows the pages its answer comes from. This folder measures how well it does that, on a public PDF with a ground truth of 100 questions.

## Summary

Two scripts measure the two halves of Klaro separately:

- **The search** (`evaluate_search.py`): is the expected phrase in at least one of the 5 chunks the search returns? **Hit rate at 5: 89 of 100 questions (89%).**
- **The cited pages** (`evaluate_cited_pages.py`): when the search found the expected phrase, does the LLM cite the expected page? **Citation recall: 69 of 89 tested questions (78%).** 57 of them (64%) are exact matches: the reply cites the expected page and no other.

Every FAIL was read, to tell Klaro's real mistakes from flaws in the ground truth (see [Why every FAIL is read](#why-every-fail-is-read)). All 11 search FAILs are real: none of the 5 returned chunks answers the question. For the LLM, of the 20 cited-page FAILs, 19 have the right answer with a wrong cited page, and 1 has a wrong answer. Klaro's weak point is the page the LLM cites.

Neither script checks whether the answer is true. That needs a judge LLM (see [Next step](#next-step)).

## Terms

| Term | Meaning |
|---|---|
| **LLM** | llama3.2:3b, which writes the reply. |
| **Embedding model** | bge-m3, which turns texts into numbers so the search can compare their meanings. |
| **Chunk** | A piece of one page, up to 200 words. |
| **Reply** | Everything the LLM returns for one question: the answer and the cited pages. |
| **Answer** | The text the LLM writes. |
| **Cited pages** | The pages the LLM lists in its reply. |
| **Ground truth** | The 100 test cases in `ground_truth.json`. |
| **Test case** | A question, with its expected page and its expected phrase. |
| **Expected page, expected phrase** | Where the PDF answers the question: the page, and a short phrase copied exactly from that page. |

## Files

| File | Job |
|---|---|
| `nist cloud computing.pdf` | The test document |
| `ground_truth.json` | The ground truth: 100 test cases |
| `evaluate_search.py` | Measures the search and writes `reports/search.md` |
| `evaluate_cited_pages.py` | Measures the cited pages and writes `reports/cited_pages.md` |
| `reports/` | The latest results. Each run replaces its report; git history keeps the older ones |

## How to run

You need the backend's virtual environment with `requirements.txt` installed, and Ollama running with both models:

```
ollama pull bge-m3
ollama pull llama3.2:3b
```

Run the scripts from the `backend` folder, as modules (`-m`), so they can import the app's code:

```
.venv\Scripts\python.exe -m evaluation.evaluate_search
.venv\Scripts\python.exe -m evaluation.evaluate_cited_pages
```

On macOS or Linux, use `.venv/bin/python`.

| Script | Models | Time (two runs) |
|---|---|---|
| `evaluate_search.py` | bge-m3 | 10 to 15 s |
| `evaluate_cited_pages.py` | bge-m3, then llama3.2:3b | 2 min 28 s to 2 min 40 s |

These times were measured on a laptop with an NVIDIA GeForce RTX 3050 Laptop GPU (4 GB), an Intel Core i5-12500H and 16 GB of RAM. bge-m3 ran entirely on the GPU. llama3.2:3b ran 26 of its 29 layers on the GPU and 3 on the CPU, because Ollama keeps 1 GB of GPU memory free and the whole LLM would have left less. Without a GPU, expect longer times.

Each run reads and embeds the PDF into an in-memory database. It never touches the app's database, and it works on any clone.

## What is measured

Each test case of the ground truth looks like this:

```json
{
  "question": "What real-world comparison is used to explain the cloud carrier's job?",
  "expected_page": 7,
  "expected_phrase": "akin to the power distributor for the electric grid"
}
```

The expected phrase marks where the PDF answers the question. It is never compared with the LLM's answer.

### The search

The script cuts the PDF into chunks and embeds them the way an upload does. Then it asks each question and takes the 5 closest chunks.

- **Pass:** the expected phrase is inside at least one of the 5 chunks.
- **Score:** the **hit rate at 5**, the share of questions that pass.

The search check uses only the expected phrase. The expected page is for the cited-page check, because the LLM cites pages, not chunks. A page could not decide the search check anyway: a page can have several chunks, and the search can return the wrong chunk of the right page.

Other retrieval scores exist. Only the hit rate is computed:

| Score | What it asks | Here |
|---|---|---|
| **Hit rate at 5** (computed) | Did at least one chunk holding the expected phrase come back? | 1 or 0 per question, then averaged. |
| Recall at 5 | What share of the chunks holding the expected phrase came back? | Equal to the hit rate when one chunk holds the phrase. 10 of the 100 phrases sit in the 40-word overlap and are in two chunks: finding one of the two gives a recall of 1/2. |
| MRR (mean reciprocal rank) | How high was the first chunk holding the expected phrase? | Rank 1 gives 1, rank 2 gives 0.5, rank 5 gives 0.2, then averaged. Not computed: the search returns its 5 chunks in course order, but each one keeps its similarity score, so the rank could be recovered. |
| Precision at 5 | What share of the 5 returned chunks hold the expected phrase? | At most 1/5 when one chunk holds the phrase, so it says little here. |
| nDCG at 5 | Are the most useful chunks ranked first? | Needs a usefulness grade for each chunk; rarely needed with one right chunk. |

### The cited pages

The LLM gets the same prompt as in the app (`build_prompt` in `app/rag/prompt.py`) with the 5 chunks, and returns its reply.

- **Tested only when the search passed.** If the search missed, the LLM never saw the expected phrase, and a FAIL would be the search's fault. These questions are reported as "not tested".
- **Pass:** the expected page is among the cited pages.
- **Score:** the **citation recall**, the share of tested questions that pass. Each question has one expected page, so it is 1 or 0 per question, then averaged.
- **Exact match:** the reply cites the expected page and no other. An LLM that cites every page would always pass, so the report counts the passes that cite more than one page. The other passes are the exact matches.
- **Citation precision** (the share of cited pages that are the expected page) is not computed: an extra cited page is not always wrong, since an answer can rightly use two pages.
- **Accuracy** is not used. Counted over pages, most pages are rightly not cited, so it looks high even for a wrong reply: with 5 different pages given, a reply citing one wrong page still gets 3 of the 5 pages right.

### What is not measured

- **Whether the answer is true (correctness).** Say the chunks hold "I went to the coffee shop at noon" on page 3. The LLM answers "At noon, you went to the restaurant" and cites page 3. The cited-page check passes, but the answer is wrong.
- **Whether the answer says only what the chunks say (faithfulness).**
- **Which pages the LLM really used.** A script only sees the cited pages. An LLM that uses the expected page but cites another one fails. An LLM that uses a wrong page but also cites the expected one passes.

The cited-page check answers one question only: **is the expected page among the pages shown under the answer?**

## How the ground truth was built

- **Document:** NIST SP 500-292, *NIST Cloud Computing Reference Architecture* (September 2011), 35 pages, in English. It is a work of the U.S. federal government, so it is not subject to copyright in the United States and can be shared in this repository.
- **Questions** are written the way a student would ask them. The wording is natural ("What is taxonomy?" when that is the natural question). It is neither copied from the text nor reworded on purpose.
- **Expected phrases** are copied from the text that pypdf extracts. The app's chunks are made of that same text, so a phrase matches its chunk character for character.
- **One page only:** each expected phrase appears on its expected page and nowhere else. Otherwise, an LLM citing another page that holds the same sentence would fail unfairly.
- **Whole inside a chunk:** chunks overlap by 40 words, so any phrase of up to 41 words sits whole inside at least one chunk. The longest expected phrase has 18 words.
- **Expected pages** count the pages of the file from 1, like a PDF viewer's page counter and like Klaro. They are not the numbers printed on the pages: file page 8 is printed "1".
- **Left out:** questions the PDF answers in two places, and pages with too little text to make a chunk (page 26).

A script checked all 100 expected phrases: each one is found in a chunk of its expected page, and nowhere else.

## How to read a PASS or a FAIL

| Result | What it proves |
|---|---|
| Search PASS | A returned chunk holds the expected phrase. This is proof. |
| Search FAIL | A lead, not proof: another returned chunk might answer the question in other words, and a script cannot see that. |
| Cited-page PASS | The expected page is among the cited pages. (The answer is not checked). |
| Cited-page FAIL | The expected page is not among the cited pages (The answer may still be right) |

## Why every FAIL is read

A script only compares text, so it cannot tell whether a FAIL is Klaro's mistake or a flaw in the ground truth. Reading each FAIL puts it in one of these cases:

| Check | Case | What reading shows | What to do |
|---|---|---|---|
| Search check | Real miss | None of the 5 returned chunks answers the question. | Keep it: the FAIL is honest. |
| Search check | False FAIL | A returned chunk answers the question in other words, but the expected phrase is in another chunk. The search did its job; the ground truth missed this second place. | Fix the ground truth: reword the question so only one place answers it, or remove it. |
| Cited-page check | Wrong answer | The LLM answered from the wrong chunk. | Keep it: the user is sent to the wrong page (with a wrong answer too). |
| Cited-page check | Wrong cited page | The answer is right, but the expected page is not among the cited pages. | Keep it: the user is sent to the wrong page. |
| Cited-page check | False FAIL | A cited page also answers the question, in other words. | Fix the ground truth. |

Reading the FAILs has two goals:

- **Make the score exact.** Each false FAIL makes the score lower than the truth, so a score is a minimum until its FAILs are read. Questions written by hand can miss a second place that answers them, so a few false FAILs were possible. None was found.
- **Find out why Klaro fails.** Patterns in the real FAILs show what to improve (see [Results and error analysis](#results-and-error-analysis-2026-12-23)).

## Results and error analysis (2026-12-23)

Settings: bge-m3 embeddings, 72 chunks of up to 200 words with a 40-word overlap, 5 chunks per question, and llama3.2:3b at temperature 0.

### Search: hit rate at 5, 89 of 100 (89%)

All 11 FAILs were read (9, 22, 27, 32, 33, 34, 36, 57, 70, 74, 89). In none of them do the 5 returned chunks answer the question in other words, so all 11 are real misses and 89% is the actual hit rate. In 5 of them (32, 34, 36, 57, 89), a returned chunk is on the right topic but does not answer the question.

There are two patterns. Both are guesses: proving them would need the similarity scores.

- **Page 21:** 4 of its 5 questions fail (32, 33, 34, 36). The page mixes several topics: the physical layer, service management, and a list of business tasks. Meanwhile, a general chunk about the cloud consumer (page 12) is returned for 6 of the 11 FAILs, and it shares the questions' words. A chunk about many topics seems to lose against a general chunk that uses the same words.
- **Chunk edges:** for 22 and 70, the expected phrase is in the chunk right after a returned one. For 70, the sentence is cut in two: the returned chunk ends at "(e.g., host" and the next one holds "firewalls".

### Cited pages: citation recall, 69 of 89 tested (78%)

The 11 search FAILs were not tested. 12 of the 69 passes cite more than one page, so the exact matches are 57 of 89 (64%). No reply cites more than 3 pages.

All 20 FAILs were read:

| What happened | Questions |
|---|---|
| Right answer, **invented page**: the LLM cites a number that is none of the pages of its 5 chunks. Most of these numbers appear in the chunks as reference markers ("[1]", "[2]", "[7]", "[9]") or as a glossary item number ("16."). | 65, 71, 72, 92, 93, 94 |
| Right answer, **wrong page among the 5**: the answer's wording comes from the chunk of the expected page, but the LLM cites another of its pages. | 1, 16, 18, 25, 26, 38, 39, 40, 62, 63, 85, 87, 95 |
| **Wrong answer**: the LLM answered from a page 12 chunk instead of the page 22 one. It cited page 12, where its answer comes from, and page 14. | 37 |

No FAIL comes from the ground truth. Only the answers of the 20 FAILs were read, not those of the 69 passes.

**Repeatability:** the 20 FAILs were run a second time and cited exactly the same pages. A second full run of both scripts later the same day gave the same 100 results.

## Design choices

- **Two scripts.** The search check needs only bge-m3 and takes 10 to 15 s, so search settings can be tuned without waiting for the LLM. `evaluate_cited_pages.py` reuses its functions, so both measure the same search.
- **The app's own code.** Chunks are saved to and loaded from an in-memory SQLite database through the app's functions, so they get the same ids and the same float32 numbers as in the app.
- **The LLM is tested only after a search pass,** so each FAIL points to one part of Klaro.
- **Temperature 0,** set in `app/rag/ollama_client.py` for the app too. The LLM always picks its most likely next word, so two runs give the same replies, and runs with different LLMs or settings can be compared.
- **Reports are replaced on each run and committed.** Git history keeps the older results.

## Limits

- One document and 100 questions, all written by one person, in English only.
- The answer is not graded (see [What is not measured](#what-is-not-measured)).
- The search check looks for the exact phrase. A chunk that answers in other words is found only by reading the FAILs.
- Temperature 0 is repeatable in practice, not strictly: tiny rounding differences in the hardware can rarely change a word.
- The results hold for the settings above. Changing the chunking, a model or the prompt requires a new run.

## Next step

Grade the answer with a judge LLM. Given the question, the expected phrase, the chunks and the LLM's answer, the judge decides whether the answer is correct and whether it says only what the chunks say. Tools such as RAGAS work this way. The judge must be stronger than llama3.2:3b to be trusted, and its verdicts must be checked by reading a sample.

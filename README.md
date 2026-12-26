<div align="center">

# Klaro

**Ask your own PDF a question. Get an answer, and the pages it comes from.**

A local RAG app for revising a course or finding a clause in a contract.
Built from scratch with FastAPI, SQLite, Ollama and Angular, and measured on a 100-question ground truth.

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.168-009688?logo=fastapi&logoColor=white)
![Angular](https://img.shields.io/badge/Angular-22-DD0031?logo=angular&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-local_LLM-000000?logo=ollama&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-plain_SQL-003B57?logo=sqlite&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow)

</div>

<img width="1917" height="866" alt="image" src="https://github.com/user-attachments/assets/fa6ad320-e2a4-4779-b1ea-550ecae388f2" />


## Highlights

- **A RAG pipeline written by hand, without LangChain:** pypdf, chunking, bge-m3 embeddings, a NumPy search and llama3.2:3b. Each step is a short function that can be read, tested and explained.
- **Measured, not guessed:** a hit rate at 5 of 89% for the search and a citation recall of 78% for the cited pages, on 100 questions. Every FAIL was read by hand to find out why.
- **Runs entirely on your computer:** the PDF, the database and both models never leave it.
- **Tested:** 24 backend tests that run without Ollama, and CI on every pull request.

## Contents

- [Why Klaro](#why-klaro)
- [Features](#features)
- [How it works](#how-it-works)
- [Evaluation](#evaluation)
- [Design decisions](#design-decisions)
- [Tech stack](#tech-stack)
- [Getting started](#getting-started)
- [API](#api)
- [Tests and CI](#tests-and-ci)
- [Project structure](#project-structure)
- [Limitations](#limitations)
- [Roadmap](#roadmap)
- [Credits and license](#credits-and-license)
- [Author](#author)

## Why Klaro

When you revise for an exam or do your homework, the internet covers far more than your course requires, and that can confuse you. The answer you need is in your own course: the 60-page PDF from your teacher. At work, the document is often not on the internet at all: a contract, a policy document, a project report.

Klaro lets you ask that PDF a question in plain words. It answers using only that document and lists the pages the answer comes from. The PDF stays open next to the chat, so you can check those pages right away.

## Features

- **Upload a PDF.** Klaro reads it, cuts it into chunks and embeds them. A file that is not a PDF, or a scanned PDF with no text, is refused with a clear message.
- **Ask questions about one document.** The LLM gets only the chunks (pieces of up to 200 words) of that document that are closest to your question, and is told to say when they do not answer it.
- **See the cited pages** under each answer, as small page tags.
- **Read the PDF next to the chat,** in the browser's own PDF viewer.
- **Delete a document** everywhere: from the sidebar, the database and the saved PDFs.
- **Choose a theme:** blue, dark or warm. The choice is kept after a reload.

## How it works

Klaro is a Retrieval-Augmented Generation (RAG) app: it first **retrieves** the chunks of your PDF closest to your question, then lets the LLM **generate** an answer from those chunks only.

```mermaid
flowchart LR
    subgraph Upload["Upload: once per PDF"]
        direction TB
        A["PDF"] --> B["pypdf<br/>the text of each page"]
        B --> C["Chunks<br/>up to 200 words,<br/>40 words of overlap,<br/>never across pages"]
        C --> D["bge-m3<br/>one embedding per chunk"]
        D --> E[("SQLite<br/>chunks and embeddings")]
        A --> F["data/pdfs/3.pdf<br/>shown next to the chat"]
    end
    subgraph Ask["Question: each time"]
        direction TB
        Q["Question"] --> QE["bge-m3<br/>the question's embedding"]
        QE --> S["Search<br/>dot product with each chunk,<br/>the 5 closest,<br/>back in course order"]
        S --> P["Prompt<br/>each chunk labelled [Page N]"]
        P --> L["llama3.2:3b<br/>temperature 0,<br/>JSON reply format"]
        L --> R["Reply<br/>the answer and the cited pages"]
    end
    E --> S
```

1. **Read:** pypdf extracts the text of each page, with its page number.
2. **Chunk:** each page is cut into chunks of up to 200 words, and each chunk repeats the last 40 words of the one before. Pages with fewer than 15 words are skipped.
3. **Embed:** bge-m3, run by Ollama, turns each chunk into a list of numbers that represents its meaning. The chunks and their embeddings are saved in SQLite.
4. **Search:** the question is embedded the same way. Its dot product with each chunk's embedding measures how close their meanings are, and the 5 closest chunks are kept, then put back in course order.
5. **Prompt:** the 5 chunks go into the prompt, each labelled with its page, together with the question and the instructions: use only these chunks, and list the pages used.
6. **Reply:** llama3.2:3b writes the reply in a fixed JSON format with two fields: the **answer** (its text) and the **cited pages**.

## Evaluation

Klaro was measured on a public document, NIST SP 500-292, *NIST Cloud Computing Reference Architecture* (35 pages). The ground truth has 100 questions written by hand, the way a student would ask them. Each one comes with its **expected page** and an **expected phrase** copied word for word from that page.

The two halves of Klaro are measured separately, so each FAIL points to one part:

| What is checked | Score | Result |
|---|---|---|
| **The search:** is the expected phrase in one of the 5 chunks it returns? | Hit rate at 5 | **89 / 100 (89%)** |
| **The cited pages:** is the expected page among the pages the LLM cites? Tested only when the search passed. | Citation recall | **69 / 89 (78%)** |
| The same, with the expected page as the only cited page | Exact match | **57 / 89 (64%)** |

**What reading every FAIL showed:**

- **All 11 search FAILs are real misses:** none of the 5 returned chunks answers the question, not even in other words.
- **4 of the 11 failed questions have their expected phrase on page 21**, a page that mixes several topics. A guess, not proven: a chunk about many topics loses against a more general chunk that uses the same words as the question.
- **19 of the 20 cited-page FAILs have the right answer with a wrong cited page.** 6 of the 20 cite a page that none of the 5 chunks came from; most of those numbers appear in the chunks as reference markers, like "[9]". Klaro's weak point is the page the LLM cites.
- **The results repeat:** with the temperature at 0, a second full run gave the same 100 results.

### What these numbers do not say

- **Whether the answer is true.** Neither check grades the answer itself. If the chunks say "the meeting is at noon in room 3" and the LLM answers "at noon in room 5" while citing the right page, the cited-page check passes.
- **Whether the answer says only what the chunks say** (faithfulness).
- **Which pages the LLM really used.** A script only sees the pages the LLM lists.
- **How Klaro does on other documents.** The results come from one English document and 100 questions written by one person, with the settings above. Changing the chunking, a model or the prompt requires a new run.

Grading the answers needs a judge LLM, stronger than llama3.2:3b, whose verdicts are themselves checked on a sample (the approach of tools such as RAGAS). That is the next step.

The full method, the meaning of each score, why other scores (recall, MRR, precision) were not used, and the analysis of every FAIL are in [backend/evaluation/README.md](backend/evaluation/README.md).

## Design decisions

| Decision | Why |
|---|---|
| Chunks never cross a page | Simplicity: each chunk has exactly one page number, stored in one column and labelled `[Page N]`. A chunk across two pages would need two. The cost: a sentence that runs onto the next page is cut between two chunks. |
| 200 words with a 40-word overlap | A sentence cut at the edge of a chunk is still whole in the next one: any phrase of up to 41 words sits whole inside a chunk. |
| 5 chunks per question | llama3.2:3b has room for 4,096 tokens, for the prompt and the reply together. 5 full chunks take about 1,925, which leaves room for the instructions, the question and the reply. |
| Chunks put back in course order | The LLM reads the chunks in the order the course explains them. |
| `[Page N]` before each chunk | It is how the LLM knows which page each chunk comes from. |
| A fixed JSON reply format | Ollama only lets the LLM write `{"answer": ..., "pages": [...]}`, so the backend never has to search the text for page numbers. |
| Temperature 0 | The same question gets the same reply, and evaluation runs can be compared. Ollama's default, 0.8, is made for chat, where variety sounds natural. |
| No vector database | For one document, a NumPy dot product over its chunks is enough. The embeddings are stored in SQLite as float32 bytes, about 4 KB per chunk. |
| Texts embedded 32 at a time | A 468-chunk PDF failed in one call on Windows: Ollama sends every text of a call to its engine at once, and Windows lets only 200 connections wait. 32 is a safe margin below 200, and the extra calls are cheap because Ollama runs on the same PC. |
| PDFs saved as `<document id>.pdf` | Two PDFs can share a name, and a name can hold characters that are unsafe in a file path. |
| The browser's own PDF viewer | Scrolling, zoom and search for free, with no PDF package. |
| Themes as CSS variables named by role | `--color-background`, `--color-text`, `--color-brand`... A theme swaps their values without touching the components. |

## Tech stack

| Part | Tool | Why |
|---|---|---|
| Backend | **FastAPI** (Python 3.12) | Request checks and clear error replies with little code, plus an interactive API page at `/docs`. |
| Database | **SQLite**, plain SQL | One file, no server to run, and every query is visible in the code. |
| PDF reading | **pypdf** | Extracts the text page by page, so every chunk keeps its page number. |
| Search | **NumPy** | The dot products between the question and the chunks. |
| Models | **Ollama**, with **bge-m3** (embeddings) and **llama3.2:3b** (LLM) | Both run locally. bge-m3 is multilingual. llama3.2:3b is small enough for a laptop: on a 4 GB GPU, 26 of its 29 layers run on the GPU. |
| Frontend | **Angular 22** with signals, plain CSS | Components, signals for the state, and no UI library. |
| Tests and CI | **pytest**, GitHub Actions | The backend tests and the frontend build run on every pull request to `main`. |

## Getting started

### What you need

- **Python 3.12**
- **Node.js** and **npm**, for the frontend
- **[Ollama](https://ollama.com)**, running, with the two models:

```
ollama pull bge-m3
ollama pull llama3.2:3b
```

### 1. The backend

From the `backend` folder:

```
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

On macOS or Linux, use `.venv/bin/python` instead of `.venv\Scripts\python.exe`.

The API runs at `http://localhost:8000`, and its interactive page at `http://localhost:8000/docs`. On its first start, the backend creates `backend/data/` with the database and the folder of saved PDFs.

### 2. The frontend

From the `frontend` folder:

```
npm install
npm start
```

Open `http://localhost:4200`, upload a PDF with the **+** button, choose it in the sidebar, and ask a question.

**Speed:** a GPU helps a lot. On a laptop with an NVIDIA GeForce RTX 3050 Laptop GPU (4 GB), the evaluation script that gets 89 LLM replies runs in about 2 and a half minutes.

## API

| Method | Path | What it does |
|---|---|---|
| `GET` | `/documents` | The list of documents: `[{"id": 1, "name": "course.pdf"}]` |
| `POST` | `/documents` | Upload a PDF (form field `pdf`): read, chunk, embed, save. Replies `{"id", "name"}`, or 400 for a file that is not a PDF or has no text. |
| `GET` | `/documents/{document_id}/pdf` | The saved PDF, for the viewer. 404 if it was not saved. |
| `DELETE` | `/documents/{document_id}` | Delete the document, its chunks and its PDF. 204, or 404 for an unknown document. |
| `POST` | `/questions` | `{"document_id": 1, "question": "..."}` gives `{"answer": "...", "pages": [12, 14]}`. |

When Ollama is not running, the endpoints that need it reply 503 with "Ollama is not running. Start Ollama and try again."

## Tests and CI

```
cd backend
.venv\Scripts\python.exe -m pytest
```

The 24 tests cover the PDF reader, the chunker, the database, the search, the prompt, the endpoints and the two evaluation checks. They replace Ollama and the real database with fakes and temporary files, so they run anywhere, in about 2 seconds.

The frontend has no automated tests yet. It is checked with `ng build`, which fails when the code does not compile, and by hand in the browser.

On every pull request to `main`, GitHub Actions runs two jobs: `test-backend` runs the 24 tests, and `build-frontend` runs `ng build`.

## Project structure

```
Klaro/
├── backend/
│   ├── app/
│   │   ├── main.py          # the FastAPI app: CORS, startup, error replies
│   │   ├── config.py        # where the database and the PDFs are kept
│   │   ├── routers/         # the endpoints: documents.py, questions.py
│   │   ├── rag/             # the pipeline: pdf_reader, chunker, ollama_client, search, prompt
│   │   └── database/        # schema.sql and the SQL queries
│   ├── evaluation/          # the ground truth, the two evaluation scripts and their reports
│   ├── tests/               # pytest, no Ollama needed
│   ├── data/                # created at startup: the database and the PDFs (ignored by Git)
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── styles.css       # the three themes, as CSS variables
│       └── app/
│           ├── components/  # sidebar, chat, question and reply bubbles, pdf-viewer, settings
│           ├── services/    # backend-client (the only file that calls the API), theme-switcher
│           └── models/      # the shapes of the data, in TypeScript
└── .github/workflows/ci.yml # runs pytest and ng build on every pull request to main
```

## Limitations

### Of the evaluation

- **The answers are not graded.** The two scores check the search and the cited pages, not whether the answer is true or faithful to the chunks (see [What these numbers do not say](#what-these-numbers-do-not-say)).
- **One document, 100 questions, one author, English only.** The scores describe Klaro on that document, not on every PDF.
- **The search check looks for the exact expected phrase.** A chunk that answers in other words is only found by reading the FAILs, which was done for all of them.
- **The results hold for the settings measured.** A new chunking, model or prompt needs a new run.
- **Temperature 0 is repeatable in practice, not strictly:** tiny rounding differences in the hardware can rarely change a word.

### Of the app

- **The cited pages are not checked.** The LLM can cite a page that none of its 5 chunks came from: 6 of the 20 cited-page FAILs did.
- **A question about a document that does not exist still gets a reply,** from an LLM that received no chunks, instead of a clear error.
- **A model that was not downloaded gives a generic 500 error,** instead of a message saying which model to pull.
- **The same PDF uploaded twice appears twice.** One copy can now be deleted.
- **Scanned PDFs are refused:** there is no OCR, so a PDF made of images has no text to read.
- **Opening the settings clears the conversation** and unselects the document.
- **One document at a time:** a question searches only the selected document.

## Roadmap

- Grade the answers with a judge LLM: correctness and faithfulness.
- Check each cited page against the pages of the 5 chunks, and drop the invented ones.
- Open the PDF viewer at a page when its page tag is clicked (the viewer accepts `#page=N`).
- Fix the known issues of the app listed above.
- Keep the conversation when the settings are open.

## Credits and license

- The evaluation document, NIST SP 500-292, is a work of the U.S. federal government, so it is not subject to copyright in the United States and can be shared in this repository.
- The gear and close icons come from Google's [Material Symbols](https://github.com/google/material-design-icons), under the Apache License 2.0.
- The models, bge-m3 (by BAAI) and Llama 3.2 (by Meta), are downloaded and run by Ollama. They are not part of this repository.

Klaro's code is under the [MIT License](LICENSE).

## Author

**Nouha Chouikh**, [LinkedIn](https://www.linkedin.com/in/nouha-chouikh)

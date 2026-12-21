from fastapi import APIRouter
from pydantic import BaseModel

from app.config import DATABASE_PATH
from app.database.connection import open_connection
from app.database.document_queries import load_chunks
from app.rag.ollama_client import embed_texts, generate_answer
from app.rag.prompt import build_prompt
from app.rag.search import find_closest_chunks

router = APIRouter()


# The JSON the chat sends. FastAPI checks it and refuses it if a field is missing or wrong
class QuestionRequest(BaseModel):
    document_id: int
    question: str


@router.post("/questions")
def ask_question(question_request: QuestionRequest):
    """Answer a question using only the chunks of the selected document."""
    connection = open_connection(DATABASE_PATH)
    chunks = load_chunks(connection, question_request.document_id)
    connection.close()
    question_embedding = embed_texts([question_request.question])[0]
    closest_chunks = find_closest_chunks(question_embedding, chunks)
    prompt = build_prompt(question_request.question, closest_chunks)
    model_answer = generate_answer(prompt)
    return {"answer": model_answer["answer"], "pages": model_answer["pages"]}

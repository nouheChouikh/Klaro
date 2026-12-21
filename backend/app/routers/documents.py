from fastapi import APIRouter, UploadFile

from app.config import DATABASE_PATH
from app.database.connection import open_connection
from app.database.document_queries import load_documents, save_document
from app.rag.chunker import make_chunks
from app.rag.ollama_client import embed_texts
from app.rag.pdf_reader import read_pages

router = APIRouter()


@router.post("/documents")
def upload_document(pdf: UploadFile):
    """Read the PDF, cut it into chunks, embed them and save everything."""
    pages = read_pages(pdf.file)
    chunks = make_chunks(pages)
    texts = [chunk["text"] for chunk in chunks]
    embeddings = embed_texts(texts)
    # Open the database only now, after the slow part
    connection = open_connection(DATABASE_PATH)
    document_id = save_document(connection, pdf.filename, chunks, embeddings)
    connection.close()
    return {"id": document_id, "name": pdf.filename}


@router.get("/documents")
def list_documents():
    """Return all the documents, for the sidebar."""
    connection = open_connection(DATABASE_PATH)
    documents = load_documents(connection)
    connection.close()
    return documents

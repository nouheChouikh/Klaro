from fastapi import APIRouter, HTTPException, UploadFile
from pypdf.errors import PdfReadError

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
    # pypdf raises a PdfReadError when the file is not a PDF (a text file, an empty file...)
    try:
        pages = read_pages(pdf.file)
    except PdfReadError:
        raise HTTPException(status_code=400, detail="This file is not a PDF.")
    chunks = make_chunks(pages)
    # Check before saving, so an empty document never appears in the sidebar
    if not chunks:
        message = "This PDF has no text to read. It may be scanned images."
        raise HTTPException(status_code=400, detail=message)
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

from fastapi import APIRouter, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pypdf.errors import PdfReadError

from app.config import DATABASE_PATH, PDF_FOLDER
from app.database.connection import open_connection
from app.database.document_queries import delete_document, load_documents, save_document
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
    # Keep the PDF itself too, so the page can show it. pypdf read the file to its end:
    # seek(0) goes back to its start, otherwise read() would give nothing
    pdf.file.seek(0)
    pdf_path = PDF_FOLDER / f"{document_id}.pdf"
    pdf_path.write_bytes(pdf.file.read())
    return {"id": document_id, "name": pdf.filename}


@router.get("/documents")
def list_documents():
    """Return all the documents, for the sidebar."""
    connection = open_connection(DATABASE_PATH)
    documents = load_documents(connection)
    connection.close()
    return documents


@router.get("/documents/{document_id}/pdf")
def get_document_pdf(document_id: int):
    """Send the PDF of one document, for the viewer next to the chat."""
    # document_id: int, so FastAPI refuses anything that is not a number (like "../klaro")
    pdf_path = PDF_FOLDER / f"{document_id}.pdf"
    # No file: a document uploaded before PDFs were kept, or an id that does not exist
    if not pdf_path.exists():
        message = "The PDF of this document was not saved. Upload it again."
        raise HTTPException(status_code=404, detail=message)
    # media_type tells the browser it is a PDF, so it shows it in its PDF viewer
    return FileResponse(pdf_path, media_type="application/pdf")


# status_code=204: "done, nothing to send back"
@router.delete("/documents/{document_id}", status_code=204)
def delete_document_and_pdf(document_id: int):
    """Delete one document everywhere: its row and its chunks in the database, and its PDF file."""
    connection = open_connection(DATABASE_PATH)
    was_deleted = delete_document(connection, document_id)
    connection.close()
    if not was_deleted:
        raise HTTPException(status_code=404, detail="This document does not exist.")
    # missing_ok: a document uploaded before PDFs were kept has no file, and that is fine
    pdf_path = PDF_FOLDER / f"{document_id}.pdf"
    pdf_path.unlink(missing_ok=True)

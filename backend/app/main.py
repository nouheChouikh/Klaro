import sqlite3
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config import DATABASE_PATH, FRONTEND_URL, PDF_FOLDER
from app.database.connection import open_connection
from app.database.tables import create_tables
from app.routers import documents, questions


@asynccontextmanager
async def lifespan(app):
    # Before yield: runs once, when the server starts
    # SQLite creates the database file, but not its folder
    DATABASE_PATH.parent.mkdir(exist_ok=True)
    # The folder of the uploaded PDFs, inside data/
    PDF_FOLDER.mkdir(exist_ok=True)
    connection = open_connection(DATABASE_PATH)
    create_tables(connection)
    connection.close()
    yield
    # After yield: runs once, when the server stops (nothing to do for us)


app = FastAPI(lifespan=lifespan)
# Without this, the browser refuses to give our replies to the Angular page
# it adds a line to the backend's replies that tells the browser who may read them (exp : access-control-allow-origin: http://localhost:4200)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_URL],
    # Also answers the browser's "may I?" (preflight) before the page sends JSON
    allow_methods=["GET", "POST", "DELETE"],  # the kinds of requests the page sends
    allow_headers=["Content-Type"],  # the line that says "this body is JSON"
)
# Add the endpoints written in the routers folder
app.include_router(documents.router)
app.include_router(questions.router)


# Ollama is the only service the backend reaches over the network,
# so a ConnectionError always means that Ollama is not running
@app.exception_handler(ConnectionError)
def ollama_not_running(request, error):
    """Reply with a clear message instead of "Internal Server Error"."""
    message = "Ollama is not running. Start Ollama and try again."
    return JSONResponse(status_code=503, content={"detail": message})


# Every SQLite error belongs to the sqlite3.Error family
@app.exception_handler(sqlite3.Error)
def database_error(request, error):
    """Reply with the reason why the database failed."""
    message = f"Database error: {error}"
    return JSONResponse(status_code=500, content={"detail": message})

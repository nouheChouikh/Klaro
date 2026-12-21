from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import DATABASE_PATH
from app.database.connection import open_connection
from app.database.tables import create_tables
from app.routers import documents, questions


@asynccontextmanager
async def lifespan(app):
    # Before yield: runs once, when the server starts
    # SQLite creates the database file, but not its folder
    DATABASE_PATH.parent.mkdir(exist_ok=True)
    connection = open_connection(DATABASE_PATH)
    create_tables(connection)
    connection.close()
    yield
    # After yield: runs once, when the server stops (nothing to do for us)


app = FastAPI(lifespan=lifespan)
# Add the endpoints written in the routers folder
app.include_router(documents.router)
app.include_router(questions.router)

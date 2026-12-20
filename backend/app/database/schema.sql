-- One row per uploaded PDF
CREATE TABLE IF NOT EXISTS documents (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL
);

-- One row per chunk. Chunks are saved in course order, so their ids follow that order
CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents (id),
    page_number INTEGER NOT NULL,
    text TEXT NOT NULL,
    -- The embedding is a list of numbers, saved as raw bytes
    embedding BLOB NOT NULL
);

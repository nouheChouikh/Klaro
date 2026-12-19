from pathlib import Path

# schema.sql is in the same folder as this file
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


def create_tables(connection):
    """Create the tables the first time. Later calls change nothing."""
    schema = SCHEMA_PATH.read_text()
    # executescript can run several SQL commands, execute runs only one
    connection.executescript(schema)

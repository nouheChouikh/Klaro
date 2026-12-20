import sqlite3


def open_connection(database_path):
    """Connect to the database."""
    connection = sqlite3.connect(database_path)
    # SQLite does not check REFERENCES by default, so we turn the check on
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

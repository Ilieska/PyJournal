import sqlite3
from pathlib import Path

DATA_FILE = Path("database/journal.db")


def connect_database():
    conn = sqlite3.connect(DATA_FILE)
    conn.execute("PRAGMA case_sensitive_like = ON")
    return conn



def create_table_in_db():
    conn = connect_database()

    cursor = conn.cursor()  # create cursor
    cursor.execute(
        """--sql
        CREATE TABLE IF NOT EXISTS journals (
        id_journal INTEGER PRIMARY KEY,
        datestamp TEXT,
        journal TEXT
    )"""
    )  # Sqlite datatypes: NULL,INTEGER,REAL,TEXT,BLOB ??DATE

    conn.commit()  # Commit our command
    conn.close()  # Close connection

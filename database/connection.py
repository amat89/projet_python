import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "academique.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"


class Database:
    """Gère la connexion SQLite et la création des tables."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def initialiser(self):
        with self.get_connection() as conn:
            conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
# db.py - the only place that talks to SQLite.
import os
import sqlite3

# users.db sits next to this file, whatever folder you run python from.
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "users.db")


def get_db():
    """Open a connection; rows behave like dicts (row["username"])."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def query_one(sql, params=()):
    """Run a query and return the first row, or None."""
    conn = get_db()
    try:
        return conn.execute(sql, params).fetchone()
    finally:
        conn.close()


def query_all(sql, params=()):
    """Run a query and return every row as a list."""
    conn = get_db()
    try:
        return conn.execute(sql, params).fetchall()
    finally:
        conn.close()

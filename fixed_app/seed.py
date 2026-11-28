# seed.py - deletes and recreates users.db. Safe to run again any time.
import os
import sqlite3

from werkzeug.security import generate_password_hash

from db import DB_PATH

# Fictional lab accounts (same as CLAUDE.md shared contract).
USERS = [
    (1, "alisha", "alisha123", "admin", "Admin Alisha", "alisha@lab.local"),
    (2, "alice", "alice123", "user", "Alice Khan", "alice@lab.local"),
    (3, "bob", "bob123", "user", "Bob Raza", "bob@lab.local"),
    (4, "bisma", "bisma123", "admin", "Admin Bisma", "bisma@lab.local"),
]


def seed():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)  # start from a clean database
    conn = sqlite3.connect(DB_PATH)
    conn.execute(
        """CREATE TABLE users (
               id INTEGER PRIMARY KEY,
               username TEXT UNIQUE NOT NULL,
               password TEXT NOT NULL,
               role TEXT NOT NULL,
               display_name TEXT NOT NULL,
               email TEXT NOT NULL)"""
    )
    # FIX: store a salted hash, never the plaintext password.
    rows = [(uid, u, generate_password_hash(p), r, n, e) for uid, u, p, r, n, e in USERS]
    conn.executemany("INSERT INTO users VALUES (?, ?, ?, ?, ?, ?)", rows)
    conn.commit()
    conn.close()
    print("users.db reset (FIXED build, hashed passwords):")
    for uid, username, password, role, name, email in USERS:
        print(f"  {uid}  {username:<6} {password:<9} {role:<6} {name} <{email}>")


if __name__ == "__main__":
    seed()

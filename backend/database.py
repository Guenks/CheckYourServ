import os
import sqlite3
from collections.abc import Iterator
from typing import Annotated

from fastapi import Depends

DATABASE_PATH = os.getenv("DATABASE_PATH", "app.db")


def get_db() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DATABASE_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


DB = Annotated[sqlite3.Connection, Depends(get_db)]


def init_db() -> None:
    """Create tables if not exist."""
    with sqlite3.connect(DATABASE_PATH) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS users(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL
            )"""
        )
        conn.execute(
            """CREATE TABLE IF NOT EXISTS servers(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL REFERENCES users(id),
                address TEXT NOT NULL,
                name TEXT NOT NULL,
                edition TEXT NOT NULL CHECK (edition IN ('java', 'bedrock')),
                UNIQUE(user_id, address, edition)
            )"""
        )

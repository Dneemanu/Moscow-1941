"""
database.py — SQLite-каталог медиаматериалов для «МОСКВА: 1941».
"""

import sqlite3
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "media.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "original_name": row["original_name"],
        "stored_name": row["stored_name"],
        "mime_type": row["mime_type"],
        "size_bytes": row["size_bytes"],
        "created_at": row["created_at"],
    }


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS media (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                mime_type TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_media(
    original_name: str,
    stored_name: str,
    mime_type: str,
    size_bytes: int,
) -> dict:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn = _connect()
    try:
        cur = conn.execute(
            """
            INSERT INTO media (
                original_name, stored_name, mime_type, size_bytes, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (original_name, stored_name, mime_type, size_bytes, created_at),
        )
        conn.commit()
        new_id = cur.lastrowid
        row = conn.execute(
            "SELECT * FROM media WHERE id = ?", (new_id,)
        ).fetchone()
        return _row_to_dict(row)
    finally:
        conn.close()


def list_media() -> list[dict]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT * FROM media ORDER BY id DESC"
        ).fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


def get_media(media_id: int) -> dict | None:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT * FROM media WHERE id = ?", (media_id,)
        ).fetchone()
        return _row_to_dict(row) if row is not None else None
    finally:
        conn.close()


import sqlite3
from datetime import datetime, timezone
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "media.db"


def _connect() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def _row_to_dict(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "original_name": row["original_name"],
        "stored_name": row["stored_name"],
        "mime_type": row["mime_type"],
        "size_bytes": row["size_bytes"],
        "created_at": row["created_at"],
    }


def init_db() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = _connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS media (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                original_name TEXT NOT NULL,
                stored_name TEXT NOT NULL UNIQUE,
                mime_type TEXT NOT NULL,
                size_bytes INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def add_media(
    original_name: str,
    stored_name: str,
    mime_type: str,
    size_bytes: int,
) -> dict:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    conn = _connect()
    try:
        cur = conn.execute(
            """
            INSERT INTO media (
                original_name, stored_name, mime_type, size_bytes, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (original_name, stored_name, mime_type, size_bytes, created_at),
        )
        conn.commit()
        new_id = cur.lastrowid
        row = conn.execute(
            "SELECT * FROM media WHERE id = ?", (new_id,)
        ).fetchone()
        if row is None:
            raise RuntimeError("Failed to retrieve inserted media")
        return _row_to_dict(row)
    finally:
        conn.close()


def list_media() -> list[dict]:
    conn = _connect()
    try:
        rows = conn.execute(
            "SELECT * FROM media ORDER BY id DESC"
        ).fetchall()
        return [_row_to_dict(r) for r in rows]
    finally:
        conn.close()


def get_media(media_id: int) -> dict | None:
    conn = _connect()
    try:
        row = conn.execute(
            "SELECT * FROM media WHERE id = ?", (media_id,)
        ).fetchone()
        return _row_to_dict(row) if row is not None else None
    finally:
        conn.close()
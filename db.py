import sqlite3
from pathlib import Path

DB_PATH = Path("users.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            name TEXT,
            phone TEXT,
            region TEXT,
            telegram_username TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def upsert_user(user_id: int, name: str = None, phone: str = None, region: str = None, username: str = None):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT user_id FROM users WHERE user_id=?", (user_id,))
    exists = cur.fetchone() is not None
    if exists:
        cur.execute(
            "UPDATE users SET name=COALESCE(?, name), phone=COALESCE(?, phone), region=COALESCE(?, region), telegram_username=COALESCE(?, telegram_username) WHERE user_id=?",
            (name, phone, region, username, user_id),
        )
    else:
        cur.execute(
            "INSERT INTO users(user_id, name, phone, region, telegram_username) VALUES(?,?,?,?,?)",
            (user_id, name, phone, region, username),
        )
    conn.commit()
    conn.close()


def get_user(user_id: int):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM users WHERE user_id=?", (user_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None



import sqlite3
from contextlib import closing
from pathlib import Path

DB = Path(__file__).with_name("chat_history.db")


def create_table():
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS session_chats (
                id INTEGER PRIMARY KEY,
                chat_id TEXT NOT NULL,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                time TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_chat(chat_id, question, answer):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute(
            "INSERT INTO session_chats(chat_id, question, answer) VALUES (?, ?, ?)",
            (chat_id, question, answer),
        )


def get_history(chat_id):
    with closing(sqlite3.connect(DB)) as db:
        return db.execute(
            "SELECT question, answer, time FROM session_chats WHERE chat_id = ? ORDER BY id",
            (chat_id,),
        ).fetchall()


def clear_history(chat_id):
    with closing(sqlite3.connect(DB)) as db, db:
        db.execute("DELETE FROM session_chats WHERE chat_id = ?", (chat_id,))

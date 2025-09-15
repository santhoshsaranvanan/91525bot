# backend/utils/storage.py
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "appointments.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            first_name TEXT,
            last_name TEXT,
            email TEXT,
            phone TEXT,
            date TEXT,
            time TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    conn.close()

def save_appointment(user_id, slots: dict):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        INSERT INTO appointments (user_id, first_name, last_name, email, phone, date, time)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user_id,
            slots.get("first_name"),
            slots.get("last_name"),
            slots.get("email"),
            slots.get("phone"),
            slots.get("date"),
            slots.get("time"),
        ),
    )
    conn.commit()
    conn.close()

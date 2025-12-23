import sqlite3
from datetime import datetime

DB_NAME = "usage.db"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS api_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            api_key TEXT,
            file_type TEXT,
            pages INTEGER,
            timestamp TEXT
        )
    """)

    conn.commit()
    conn.close()

def log_usage(api_key: str, file_type: str, pages: int | None):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO api_usage (api_key, file_type, pages, timestamp)
        VALUES (?, ?, ?, ?)
    """, (
        api_key,
        file_type,
        pages,
        datetime.utcnow().isoformat()
    ))

    conn.commit()
    conn.close()

def get_monthly_usage(api_key: str) -> int:
    conn = get_connection()
    cursor = conn.cursor()

    start_of_month = datetime.utcnow().replace(
        day=1, hour=0, minute=0, second=0, microsecond=0
    ).isoformat()

    cursor.execute("""
        SELECT COUNT(*) FROM api_usage
        WHERE api_key = ?
        AND timestamp >= ?
    """, (api_key, start_of_month))

    count = cursor.fetchone()[0]
    conn.close()
    return count

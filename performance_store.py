
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "performance.db"


def initialize_performance_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS performance (
                response_id TEXT PRIMARY KEY,
                response_time REAL NOT NULL CHECK(response_time >= 0),
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_performance(response_id, response_time):
    initialize_performance_db()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO performance (
                response_id,
                response_time
            )
            VALUES (?, ?)
            ON CONFLICT(response_id) DO NOTHING
        """, (response_id, response_time))


def get_performance_stats():
    initialize_performance_db()

    with sqlite3.connect(DB_PATH) as conn:
        total, average, fastest, slowest = conn.execute("""
            SELECT
                COUNT(*),
                COALESCE(AVG(response_time), 0),
                COALESCE(MIN(response_time), 0),
                COALESCE(MAX(response_time), 0)
            FROM performance
        """).fetchone()

    return {
        "total": total,
        "average": average,
        "fastest": fastest,
        "slowest": slowest
    }

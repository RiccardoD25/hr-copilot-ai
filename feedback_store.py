import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "feedback.db"


def initialize_feedback_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS feedback (
                response_id TEXT PRIMARY KEY,
                rating INTEGER NOT NULL CHECK(rating IN (0, 1)),
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

def save_feedback(response_id, rating):
    initialize_feedback_db()

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO feedback (response_id, rating)
            VALUES (?, ?)
            ON CONFLICT(response_id) DO UPDATE SET
                rating = excluded.rating,
                timestamp = CURRENT_TIMESTAMP
        """, (response_id, rating))

def get_feedback_stats():
    initialize_feedback_db()

    with sqlite3.connect(DB_PATH) as conn:
        total, positive, negative = conn.execute("""
            SELECT
                COUNT(*),
                COALESCE(SUM(CASE WHEN rating = 1 THEN 1 ELSE 0 END), 0),
                COALESCE(SUM(CASE WHEN rating = 0 THEN 1 ELSE 0 END), 0)
            FROM feedback
            WHERE response_id != 'test_response_001'
        """).fetchone()

    satisfaction = (positive / total * 100) if total > 0 else 0

    return {
        "total": total,
        "positive": positive,
        "negative": negative,
        "satisfaction": satisfaction
    }
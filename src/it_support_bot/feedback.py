"""SQLite-backed user feedback and interaction telemetry store."""

from __future__ import annotations

import sqlite3
from pathlib import Path

from it_support_bot.models import FeedbackEntry


class FeedbackStore:
    """Persists user ratings (thumbs up/down) and comments for continuous prompt tuning."""

    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    interaction_id TEXT NOT NULL,
                    session_id TEXT NOT NULL,
                    rating TEXT NOT NULL CHECK(rating IN ('up', 'down')),
                    comment TEXT NOT NULL DEFAULT '',
                    intent TEXT NOT NULL DEFAULT '',
                    escalated INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.commit()

    def log_feedback(self, entry: FeedbackEntry) -> int:
        """Insert a feedback record and return its row ID."""
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO feedback (
                    interaction_id, session_id, rating, comment, intent, escalated, created_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    entry.interaction_id,
                    entry.session_id,
                    entry.rating,
                    entry.comment,
                    entry.intent,
                    int(entry.escalated),
                    entry.created_at.isoformat(),
                ),
            )
            conn.commit()
            return int(cursor.lastrowid or 0)

    def get_summary(self) -> dict[str, object]:
        """Return aggregate satisfaction metrics and recent negative feedback."""
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT
                    COUNT(*) AS total,
                    SUM(CASE WHEN rating = 'up' THEN 1 ELSE 0 END) AS positive,
                    SUM(CASE WHEN rating = 'down' THEN 1 ELSE 0 END) AS negative
                FROM feedback
                """
            ).fetchone()

            total = int(row["total"] or 0)
            positive = int(row["positive"] or 0)
            negative = int(row["negative"] or 0)
            csat = round((positive / total) * 100.0, 2) if total > 0 else 0.0

            recent_rows = conn.execute(
                """
                SELECT interaction_id, session_id, rating, comment, intent, created_at
                FROM feedback
                ORDER BY id DESC
                LIMIT 10
                """
            ).fetchall()

        return {
            "total_feedback": total,
            "positive": positive,
            "negative": negative,
            "satisfaction_pct": csat,
            "recent": [dict(r) for r in recent_rows],
        }

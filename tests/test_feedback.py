"""Unit tests for SQLite-backed FeedbackStore."""

from pathlib import Path

from it_support_bot.feedback import FeedbackStore
from it_support_bot.models import FeedbackEntry


def test_log_and_summarize_feedback(tmp_path: Path) -> None:
    db_path = tmp_path / "feedback.db"
    store = FeedbackStore(db_path)

    store.log_feedback(
        FeedbackEntry(
            interaction_id="int-1",
            session_id="sess-1",
            rating="up",
            intent="vpn_connectivity",
        )
    )
    store.log_feedback(
        FeedbackEntry(
            interaction_id="int-2",
            session_id="sess-1",
            rating="up",
            intent="password_reset",
        )
    )
    store.log_feedback(
        FeedbackEntry(
            interaction_id="int-3",
            session_id="sess-2",
            rating="down",
            comment="Needed human help",
            intent="access_requests",
            escalated=True,
        )
    )

    summary = store.get_summary()
    assert summary["total_feedback"] == 3
    assert summary["positive"] == 2
    assert summary["negative"] == 1
    assert summary["satisfaction_pct"] == 66.67
    assert len(summary["recent"]) == 3  # type: ignore[arg-type]

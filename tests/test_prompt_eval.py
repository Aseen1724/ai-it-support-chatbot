"""Tests for the prompt evaluation harness."""

from pathlib import Path

from it_support_bot.config import Settings
from it_support_bot.prompt_eval import run_evaluation


def test_offline_prompt_evaluation_meets_accuracy_bar(tmp_path: Path) -> None:
    root = Path(__file__).resolve().parents[1]
    settings = Settings(
        llm_provider="offline",
        runbooks_dir=root / "data" / "runbooks",
        eval_cases_path=root / "eval" / "test_cases.json",
        feedback_db_path=tmp_path / "feedback.db",
    )
    out_file = tmp_path / "eval_report.json"

    summary = run_evaluation(settings=settings, output_path=out_file)

    assert summary.total_cases == 12
    assert summary.intent_accuracy >= 0.9
    assert summary.escalation_accuracy >= 0.85
    assert summary.avg_keyword_recall >= 0.75
    assert out_file.exists()

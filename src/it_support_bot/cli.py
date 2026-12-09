"""Interactive CLI for chatting with the IT support bot, running evals, and viewing CSAT."""

from __future__ import annotations

import argparse
import sys
import uuid

from it_support_bot.agent import ITSupportAgent
from it_support_bot.config import get_settings
from it_support_bot.feedback import FeedbackStore
from it_support_bot.models import FeedbackEntry
from it_support_bot.prompt_eval import run_evaluation


def _run_chat() -> int:
    settings = get_settings()
    agent = ITSupportAgent(settings=settings)
    feedback = FeedbackStore(settings.feedback_db_path)
    session_id = f"cli-{uuid.uuid4().hex[:6]}"

    print("=" * 64)
    print(f"Enterprise IT Support Assistant (provider={settings.llm_provider})")
    print("Commands: /reset (new session), /quit (exit)")
    print("=" * 64)

    while True:
        try:
            user_input = input("\nYou: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nSession ended.")
            return 0

        if not user_input:
            continue
        if user_input.lower() in {"/quit", "/exit", "exit", "quit"}:
            print("Goodbye.")
            return 0
        if user_input.lower() == "/reset":
            agent.reset_session(session_id)
            print("[Session memory cleared]")
            continue

        resp = agent.ask(user_input, session_id=session_id)
        print(f"\nBot ({resp.intent.value} | conf={resp.confidence:.2f} | {resp.latency_ms}ms):")
        print(resp.answer)

        if resp.citations:
            sources = ", ".join(f"{c.source} > {c.section}" for c in resp.citations)
            print(f"\n[Runbook Sources: {sources}]")

        if resp.ticket:
            print(
                f"[Escalation Ticket Created: {resp.ticket.ticket_id} | "
                f"{resp.ticket.priority.value} | Queue: {resp.ticket.assigned_queue}]"
            )

        rating = input("\nWas this helpful? [y/n/skip]: ").strip().lower()
        if rating in {"y", "n"}:
            feedback.log_feedback(
                FeedbackEntry(
                    interaction_id=resp.interaction_id,
                    session_id=session_id,
                    rating="up" if rating == "y" else "down",
                    intent=resp.intent.value,
                    escalated=resp.escalated,
                )
            )
            print("[Feedback recorded]")


def _run_eval() -> int:
    settings = get_settings()
    summary = run_evaluation(settings=settings)
    print(f"Evaluation Complete (provider={summary.provider}, cases={summary.total_cases})")
    print(f"  Intent Accuracy:     {summary.intent_accuracy * 100:.1f}%")
    print(f"  Escalation Accuracy: {summary.escalation_accuracy * 100:.1f}%")
    print(f"  Avg Keyword Recall:  {summary.avg_keyword_recall * 100:.1f}%")
    print(f"  Avg Latency:         {summary.avg_latency_ms:.2f} ms")
    print(f"  P95 Latency:         {summary.p95_latency_ms:.2f} ms")
    return 0


def _show_feedback() -> int:
    settings = get_settings()
    store = FeedbackStore(settings.feedback_db_path)
    summary = store.get_summary()
    print(f"Total Feedback: {summary['total_feedback']}")
    print(f"Positive:       {summary['positive']}")
    print(f"Negative:       {summary['negative']}")
    print(f"CSAT:           {summary['satisfaction_pct']}%")
    return 0


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint supporting chat, eval, and feedback-stats subcommands."""
    parser = argparse.ArgumentParser(prog="it-support-cli")
    sub = parser.add_subparsers(dest="command", required=False)
    sub.add_parser("chat", help="Start interactive IT support chat")
    sub.add_parser("eval", help="Run prompt evaluation suite")
    sub.add_parser("feedback-stats", help="Show user feedback summary")

    args = parser.parse_args(argv)
    cmd = args.command or "chat"
    if cmd == "eval":
        return _run_eval()
    if cmd == "feedback-stats":
        return _show_feedback()
    return _run_chat()


if __name__ == "__main__":
    sys.exit(main())

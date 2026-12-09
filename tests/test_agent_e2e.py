"""End-to-end tests for ITSupportAgent conversation flow, memory, and citations."""

from pathlib import Path

from it_support_bot.agent import ITSupportAgent
from it_support_bot.config import Settings
from it_support_bot.models import Intent


def _build_agent(tmp_path: Path) -> ITSupportAgent:
    root = Path(__file__).resolve().parents[1]
    settings = Settings(
        llm_provider="offline",
        runbooks_dir=root / "data" / "runbooks",
        feedback_db_path=tmp_path / "feedback.db",
    )
    return ITSupportAgent(settings=settings)


def test_e2e_support_flow_and_memory(tmp_path: Path) -> None:
    agent = _build_agent(tmp_path)

    r1 = agent.ask("How do I install Docker Desktop on my laptop?", session_id="s-100")
    assert r1.intent == Intent.SOFTWARE_PROVISIONING
    assert r1.escalated is False
    assert len(r1.citations) >= 1
    assert "company portal" in r1.answer.lower() or "self service" in r1.answer.lower()

    r2 = agent.ask("What if it still didn't work and I need a ticket?", session_id="s-100")
    assert r2.escalated is True
    assert r2.ticket is not None
    assert len(agent.memory.get_history("s-100")) == 4

    agent.reset_session("s-100")
    assert agent.memory.get_history("s-100") == []

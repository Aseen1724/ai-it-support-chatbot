"""Unit tests for RunbookKnowledgeBase indexing and retrieval."""

from pathlib import Path

from it_support_bot.knowledge_base import RunbookKnowledgeBase


def test_loads_all_runbooks() -> None:
    runbooks_dir = Path(__file__).resolve().parents[1] / "data" / "runbooks"
    kb = RunbookKnowledgeBase(runbooks_dir)
    assert len(kb.documents) >= 12
    sources = {doc.metadata["source"] for doc in kb.documents}
    assert "vpn_connectivity.md" in sources
    assert "password_reset.md" in sources


def test_retrieves_relevant_vpn_section() -> None:
    runbooks_dir = Path(__file__).resolve().parents[1] / "data" / "runbooks"
    kb = RunbookKnowledgeBase(runbooks_dir)
    chunks = kb.retrieve(
        "VPN Error 412 gateway unreachable",
        top_k=2,
        source_hint="vpn_connectivity",
    )
    assert len(chunks) >= 1
    assert chunks[0].source == "vpn_connectivity.md"
    assert "gateway" in chunks[0].content.lower()


def test_empty_query_returns_no_chunks() -> None:
    runbooks_dir = Path(__file__).resolve().parents[1] / "data" / "runbooks"
    kb = RunbookKnowledgeBase(runbooks_dir)
    assert kb.retrieve("   ") == []

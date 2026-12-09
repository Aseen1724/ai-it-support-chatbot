"""Unit tests for ticket triage and escalation rules."""

from it_support_bot.models import (
    ClassificationResult,
    Intent,
    RetrievedChunk,
    TicketPriority,
)
from it_support_bot.triage import TicketTriageEngine


def _sample_chunk() -> RetrievedChunk:
    return RetrievedChunk(
        source="vpn_connectivity.md",
        section="Overview",
        content="Use Cisco AnyConnect.",
        score=2.5,
    )


def test_no_escalation_for_standard_high_confidence_query() -> None:
    engine = TicketTriageEngine(min_confidence=0.45)
    clf = ClassificationResult(intent=Intent.VPN, confidence=0.85, urgent=False)
    ticket = engine.evaluate("VPN won't connect", clf, [_sample_chunk()])
    assert ticket is None


def test_escalates_on_urgent_security_incident() -> None:
    engine = TicketTriageEngine(min_confidence=0.45)
    clf = ClassificationResult(intent=Intent.HARDWARE, confidence=0.9, urgent=True)
    ticket = engine.evaluate("My corporate laptop was stolen", clf, [_sample_chunk()])
    assert ticket is not None
    assert ticket.priority == TicketPriority.P1
    assert ticket.assigned_queue == "Desktop & Hardware Support"


def test_escalates_on_low_confidence_or_explicit_request() -> None:
    engine = TicketTriageEngine(min_confidence=0.45)
    clf = ClassificationResult(intent=Intent.UNKNOWN, confidence=0.2, urgent=False)
    ticket = engine.evaluate("Book catering for offsite", clf, [])
    assert ticket is not None
    assert ticket.ticket_id.startswith("INC-")

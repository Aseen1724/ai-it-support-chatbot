"""Ticket triage and escalation engine for unresolved or high-severity IT issues."""

from __future__ import annotations

import uuid

from it_support_bot.models import (
    ClassificationResult,
    Intent,
    RetrievedChunk,
    TicketDraft,
    TicketPriority,
)

_QUEUE_MAP: dict[Intent, str] = {
    Intent.VPN: "Network Operations (NetOps)",
    Intent.PASSWORD_RESET: "Identity & Access Management (IAM)",
    Intent.ACCESS_REQUEST: "Security & IAM Operations",
    Intent.SOFTWARE_PROVISIONING: "Endpoint Engineering",
    Intent.NETWORK_WIFI: "Workplace Network Engineering",
    Intent.HARDWARE: "Desktop & Hardware Support",
    Intent.GENERAL_IT: "IT Service Desk Tier-1",
    Intent.UNKNOWN: "IT Service Desk Tier-1",
}

_ESCALATION_PHRASES = (
    "escalate",
    "human agent",
    "open a ticket",
    "create a ticket",
    "still not working",
    "didn't work",
    "did not work",
    "certificate revoked",
    "account disabled",
)


class TicketTriageEngine:
    """Evaluates whether an interaction should be escalated to an ITSM ticket."""

    def __init__(self, min_confidence: float = 0.45) -> None:
        self.min_confidence = min_confidence

    def evaluate(
        self,
        query: str,
        classification: ClassificationResult,
        citations: list[RetrievedChunk],
    ) -> TicketDraft | None:
        """Return a structured TicketDraft if escalation criteria are met, else None."""
        lowered = query.lower()
        explicit_request = any(phrase in lowered for phrase in _ESCALATION_PHRASES)
        low_confidence = classification.confidence < self.min_confidence
        no_runbook_match = len(citations) == 0

        if not (classification.urgent or explicit_request or low_confidence or no_runbook_match):
            return None

        reasons: list[str] = []
        if classification.urgent:
            reasons.append("Urgent or security-critical keywords detected")
        if explicit_request:
            reasons.append("User requested escalation or reported unresolved issue")
        if low_confidence:
            reasons.append(f"Low intent confidence ({classification.confidence:.2f})")
        if no_runbook_match:
            reasons.append("No matching runbook guidance found")

        priority = self._determine_priority(classification, lowered)
        ticket_id = f"INC-{uuid.uuid4().hex[:6].upper()}"
        summary = query.strip().splitlines()[0][:100]

        return TicketDraft(
            ticket_id=ticket_id,
            summary=summary,
            category=classification.intent,
            priority=priority,
            assigned_queue=_QUEUE_MAP.get(classification.intent, "IT Service Desk Tier-1"),
            reason="; ".join(reasons),
            user_query=query,
        )

    @staticmethod
    def _determine_priority(classification: ClassificationResult, lowered: str) -> TicketPriority:
        if any(tok in lowered for tok in ("stolen", "lost laptop", "breach", "p1", "outage")):
            return TicketPriority.P1
        if classification.urgent or classification.intent in {
            Intent.VPN,
            Intent.PASSWORD_RESET,
            Intent.ACCESS_REQUEST,
        }:
            return TicketPriority.P2
        return TicketPriority.P3

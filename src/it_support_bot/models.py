"""Pydantic data models for intents, RAG citations, tickets, chat responses, and evals."""

from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Literal

from pydantic import BaseModel, Field


class Intent(str, Enum):
    """Supported enterprise IT support intent categories."""

    VPN = "vpn_connectivity"
    PASSWORD_RESET = "password_reset"
    ACCESS_REQUEST = "access_requests"
    SOFTWARE_PROVISIONING = "software_provisioning"
    NETWORK_WIFI = "network_wifi"
    HARDWARE = "hardware_troubleshooting"
    GENERAL_IT = "general_it"
    UNKNOWN = "unknown"


class TicketPriority(str, Enum):
    """ITSM ticket severity levels."""

    P1 = "P1 - Critical"
    P2 = "P2 - High"
    P3 = "P3 - Medium"
    P4 = "P4 - Low"


class ClassificationResult(BaseModel):
    """Output from the intent and urgency classifier."""

    intent: Intent
    confidence: float = Field(ge=0.0, le=1.0)
    matched_signals: list[str] = Field(default_factory=list)
    urgent: bool = False


class RetrievedChunk(BaseModel):
    """A ranked runbook section returned by the RAG retriever."""

    source: str
    section: str
    content: str
    score: float = Field(ge=0.0)


class TicketDraft(BaseModel):
    """Structured ITSM escalation ticket generated when automation cannot resolve."""

    ticket_id: str
    summary: str
    category: Intent
    priority: TicketPriority
    assigned_queue: str
    reason: str
    user_query: str


class ChatMessage(BaseModel):
    """Single message in a conversation session."""

    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SupportResponse(BaseModel):
    """Complete structured response returned by ITSupportAgent."""

    session_id: str
    interaction_id: str
    answer: str
    intent: Intent
    confidence: float = Field(ge=0.0, le=1.0)
    citations: list[RetrievedChunk] = Field(default_factory=list)
    escalated: bool = False
    ticket: TicketDraft | None = None
    provider: str = "offline"
    latency_ms: float = Field(ge=0.0)


class FeedbackEntry(BaseModel):
    """User feedback record stored in SQLite for continuous prompt improvement."""

    interaction_id: str
    session_id: str
    rating: Literal["up", "down"]
    comment: str = ""
    intent: str = ""
    escalated: bool = False
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class EvalCaseResult(BaseModel):
    """Evaluation result for a single prompt test case."""

    case_id: str
    prompt: str
    expected_intent: Intent
    predicted_intent: Intent
    intent_correct: bool
    expected_escalated: bool
    predicted_escalated: bool
    escalation_correct: bool
    keyword_recall: float = Field(ge=0.0, le=1.0)
    latency_ms: float = Field(ge=0.0)


class EvalSummary(BaseModel):
    """Aggregated metrics across an evaluation suite run."""

    total_cases: int
    intent_accuracy: float
    escalation_accuracy: float
    avg_keyword_recall: float
    avg_latency_ms: float
    p95_latency_ms: float
    provider: str
    results: list[EvalCaseResult]

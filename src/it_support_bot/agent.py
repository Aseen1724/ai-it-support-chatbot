"""Main LangChain-orchestrated IT Support conversational agent."""

from __future__ import annotations

import time
import uuid

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from it_support_bot.classifier import IntentClassifier
from it_support_bot.config import Settings, get_settings
from it_support_bot.knowledge_base import RunbookKnowledgeBase
from it_support_bot.llm_provider import build_chat_model
from it_support_bot.memory import ConversationMemoryStore
from it_support_bot.models import RetrievedChunk, SupportResponse
from it_support_bot.triage import TicketTriageEngine

_SYSTEM_PROMPT = """You are an Enterprise IT Support Automation Assistant.
Use the provided Runbook Context to give accurate, concise, step-by-step troubleshooting guidance.
Never invent internal URLs or commands not grounded in the runbooks.
If an escalation ticket was created, inform the user of the ticket ID and assigned queue."""

_PROMPT_TEMPLATE = ChatPromptTemplate.from_messages(
    [
        ("system", _SYSTEM_PROMPT),
        MessagesPlaceholder(variable_name="history"),
        (
            "human",
            "Runbook Context:\n{context}\n\n"
            "User Question: {question}\n\n"
            "Escalation Status: {escalation_status}",
        ),
    ]
)


def _format_context(chunks: list[RetrievedChunk]) -> str:
    if not chunks:
        return "No matching runbook sections found."
    formatted: list[str] = []
    for chunk in chunks:
        formatted.append(f"[{chunk.source} > {chunk.section}]\n{chunk.content}")
    return "\n---\n".join(formatted)


class ITSupportAgent:
    """End-to-end conversational IT support agent with RAG, memory, and ticket triage."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self.classifier = IntentClassifier()
        self.kb = RunbookKnowledgeBase(self.settings.runbooks_dir)
        self.memory = ConversationMemoryStore(max_turns=self.settings.max_history_turns)
        self.triage = TicketTriageEngine(min_confidence=self.settings.min_confidence_threshold)
        self.llm = build_chat_model(self.settings)
        self.chain = _PROMPT_TEMPLATE | self.llm | StrOutputParser()

    def ask(self, query: str, session_id: str = "default") -> SupportResponse:
        """Process a user support query and return a structured SupportResponse."""
        started = time.perf_counter()
        cleaned = query.strip()

        classification = self.classifier.classify(cleaned)
        source_hint = (
            classification.intent.value
            if classification.intent.value not in {"general_it", "unknown"}
            else None
        )
        citations = self.kb.retrieve(
            cleaned,
            top_k=self.settings.retrieval_top_k,
            source_hint=source_hint,
        )
        ticket = self.triage.evaluate(cleaned, classification, citations)

        escalation_status = (
            f"Ticket {ticket.ticket_id} ({ticket.priority.value}) routed to {ticket.assigned_queue}"
            if ticket
            else "None"
        )

        history = self.memory.get_langchain_messages(session_id)
        answer = self.chain.invoke(
            {
                "history": history,
                "context": _format_context(citations),
                "question": cleaned,
                "escalation_status": escalation_status,
            }
        )

        self.memory.add_turn(session_id, cleaned, answer)
        latency_ms = round((time.perf_counter() - started) * 1000.0, 2)

        return SupportResponse(
            session_id=session_id,
            interaction_id=uuid.uuid4().hex[:12],
            answer=answer,
            intent=classification.intent,
            confidence=classification.confidence,
            citations=citations,
            escalated=ticket is not None,
            ticket=ticket,
            provider=self.settings.llm_provider,
            latency_ms=latency_ms,
        )

    def reset_session(self, session_id: str = "default") -> None:
        """Clear conversation history for the given session."""
        self.memory.clear(session_id)

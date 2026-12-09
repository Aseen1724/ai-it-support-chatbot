"""Conversation memory manager scoped by session_id."""

from __future__ import annotations

from collections import defaultdict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from it_support_bot.models import ChatMessage


class ConversationMemoryStore:
    """In-memory windowed conversation store keyed by session_id."""

    def __init__(self, max_turns: int = 8) -> None:
        self.max_turns = max_turns
        self._sessions: dict[str, list[ChatMessage]] = defaultdict(list)

    def add_turn(self, session_id: str, user_text: str, assistant_text: str) -> None:
        """Append a user/assistant exchange and trim to the configured window."""
        history = self._sessions[session_id]
        history.append(ChatMessage(role="user", content=user_text))
        history.append(ChatMessage(role="assistant", content=assistant_text))
        max_messages = self.max_turns * 2
        if len(history) > max_messages:
            self._sessions[session_id] = history[-max_messages:]

    def get_langchain_messages(self, session_id: str) -> list[BaseMessage]:
        """Convert stored session history into LangChain BaseMessage objects."""
        messages: list[BaseMessage] = []
        for msg in self._sessions.get(session_id, []):
            if msg.role == "user":
                messages.append(HumanMessage(content=msg.content))
            else:
                messages.append(AIMessage(content=msg.content))
        return messages

    def get_history(self, session_id: str) -> list[ChatMessage]:
        """Return raw ChatMessage list for a session."""
        return list(self._sessions.get(session_id, []))

    def clear(self, session_id: str) -> None:
        """Reset conversation history for a session."""
        self._sessions.pop(session_id, None)

"""LangChain chat model factory with deterministic offline fallback and OpenAI/Ollama support."""

from __future__ import annotations

import re
from typing import Any

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from it_support_bot.config import Settings


class OfflineDeterministicChatModel(BaseChatModel):
    """LangChain-compatible local chat model that synthesizes grounded responses from RAG context.

    Enables full end-to-end execution, demos, and automated testing without external API keys.
    """

    model_name: str = "offline-deterministic-v1"

    @property
    def _llm_type(self) -> str:
        return "offline-deterministic"

    def _generate(
        self,
        messages: list[BaseMessage],
        stop: list[str] | None = None,
        run_manager: Any = None,
        **kwargs: Any,
    ) -> ChatResult:
        prompt_text = "\n".join(str(m.content) for m in messages)
        response_text = self._synthesize_from_prompt(prompt_text)
        generation = ChatGeneration(message=AIMessage(content=response_text))
        return ChatResult(generations=[generation])

    @staticmethod
    def _synthesize_from_prompt(prompt_text: str) -> str:
        context_match = re.search(
            r"Runbook Context:\n(.*?)\n\nUser Question:",
            prompt_text,
            flags=re.DOTALL,
        )
        question_match = re.search(
            r"User Question:\s*(.*?)(?:\n\n|$)",
            prompt_text,
            flags=re.DOTALL,
        )
        escalation_match = re.search(r"Escalation Status:\s*(.+)", prompt_text)

        context = context_match.group(1).strip() if context_match else ""
        question = question_match.group(1).strip() if question_match else ""
        escalation_note = escalation_match.group(1).strip() if escalation_match else ""

        if not context or context == "No matching runbook sections found.":
            base = (
                "I could not find a specific enterprise IT runbook matching your request "
                f"(\"{question[:120]}\"). I have flagged this for the IT Service Desk so an "
                "engineer can assist you directly."
            )
            if escalation_note and "none" not in escalation_note.lower():
                return f"{base}\n\n{escalation_note}"
            return base

        # Extract the top runbook blocks and format a crisp, actionable answer
        blocks = [blk.strip() for blk in context.split("\n---\n") if blk.strip()]
        top_block = blocks[0]
        lines = [line.strip() for line in top_block.splitlines() if line.strip()]
        header = lines[0] if lines else "IT Runbook Guidance"
        steps = "\n".join(lines[1:8]) if len(lines) > 1 else top_block

        reply_parts = [
            f"Based on **{header}**, here are the recommended resolution steps:",
            "",
            steps,
        ]
        if len(blocks) > 1:
            second_header = blocks[1].splitlines()[0].strip()
            reply_parts.append(f"\nAdditional reference: *{second_header}*.")
        if escalation_note and "none" not in escalation_note.lower():
            reply_parts.append(f"\n**Escalation Notice:** {escalation_note}")

        return "\n".join(reply_parts)


def build_chat_model(settings: Settings) -> BaseChatModel:
    """Instantiate the configured LangChain chat model."""
    provider = settings.llm_provider.lower()

    if provider == "openai":
        if not settings.openai_api_key:
            raise ValueError("OPENAI_API_KEY must be set when LLM_PROVIDER=openai.")
        from langchain_openai import ChatOpenAI  # type: ignore[import-not-found]

        return ChatOpenAI(
            api_key=settings.openai_api_key,
            model=settings.openai_model,
            temperature=0.1,
        )

    if provider == "ollama":
        from langchain_ollama import ChatOllama  # type: ignore[import-not-found]

        return ChatOllama(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            temperature=0.1,
        )

    return OfflineDeterministicChatModel()

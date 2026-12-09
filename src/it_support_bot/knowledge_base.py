"""Runbook knowledge base loader and TF-IDF/BM25-inspired RAG retriever."""

from __future__ import annotations

import math
import re
from collections import Counter
from pathlib import Path

from langchain_core.documents import Document

from it_support_bot.models import RetrievedChunk

_STOPWORDS = frozenset(
    {
        "a",
        "an",
        "and",
        "are",
        "as",
        "at",
        "be",
        "by",
        "for",
        "from",
        "has",
        "he",
        "in",
        "is",
        "it",
        "its",
        "of",
        "on",
        "or",
        "that",
        "the",
        "to",
        "was",
        "were",
        "will",
        "with",
        "you",
        "your",
        "my",
        "i",
        "can",
        "do",
        "not",
        "if",
    }
)


def _tokenize(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if len(t) > 1 and t not in _STOPWORDS]


def _split_markdown_sections(text: str, source_name: str) -> list[Document]:
    """Split a markdown runbook into section-level LangChain Documents."""
    lines = text.splitlines()
    title = source_name
    current_section = "Overview"
    buffer: list[str] = []
    docs: list[Document] = []

    def _flush() -> None:
        body = "\n".join(buffer).strip()
        if body:
            docs.append(
                Document(
                    page_content=body,
                    metadata={
                        "source": source_name,
                        "title": title,
                        "section": current_section,
                    },
                )
            )

    for line in lines:
        if line.startswith("# "):
            _flush()
            buffer.clear()
            title = line[2:].strip()
            current_section = title
        elif line.startswith("## ") or line.startswith("### "):
            _flush()
            buffer.clear()
            current_section = line.lstrip("#").strip()
        else:
            buffer.append(line)

    _flush()
    return docs


class RunbookKnowledgeBase:
    """In-memory RAG index over markdown IT runbooks using BM25 scoring."""

    def __init__(self, runbooks_dir: Path) -> None:
        self.runbooks_dir = runbooks_dir
        self.documents: list[Document] = []
        self._doc_tokens: list[list[str]] = []
        self._doc_freqs: Counter[str] = Counter()
        self._avg_doc_len: float = 0.0
        self.reload()

    def reload(self) -> None:
        """Load and index all markdown runbooks from disk."""
        self.documents.clear()
        self._doc_tokens.clear()
        self._doc_freqs.clear()

        if not self.runbooks_dir.exists():
            self._avg_doc_len = 0.0
            return

        for md_file in sorted(self.runbooks_dir.glob("*.md")):
            raw = md_file.read_text(encoding="utf-8")
            self.documents.extend(_split_markdown_sections(raw, md_file.name))

        for doc in self.documents:
            header = f"{doc.metadata.get('title', '')} {doc.metadata.get('section', '')}"
            tokens = _tokenize(f"{header} {doc.page_content}")
            self._doc_tokens.append(tokens)
            for unique_tok in set(tokens):
                self._doc_freqs[unique_tok] += 1

        total_len = sum(len(toks) for toks in self._doc_tokens)
        self._avg_doc_len = total_len / len(self._doc_tokens) if self._doc_tokens else 0.0

    def retrieve(
        self,
        query: str,
        top_k: int = 3,
        source_hint: str | None = None,
    ) -> list[RetrievedChunk]:
        """Return top-k relevant runbook chunks scored with BM25 + optional source boost."""
        if not self.documents or not query.strip():
            return []

        query_tokens = _tokenize(query)
        if not query_tokens:
            return []

        n_docs = len(self.documents)
        k1 = 1.5
        b = 0.75
        scored: list[tuple[float, Document]] = []

        for doc, doc_toks in zip(self.documents, self._doc_tokens, strict=True):
            if not doc_toks:
                continue
            tf_counts = Counter(doc_toks)
            doc_len = len(doc_toks)
            score = 0.0
            for q_tok in query_tokens:
                tf = tf_counts.get(q_tok, 0)
                if tf == 0:
                    continue
                df = self._doc_freqs.get(q_tok, 0)
                idf = math.log((n_docs - df + 0.5) / (df + 0.5) + 1.0)
                denom = tf + k1 * (1.0 - b + b * (doc_len / (self._avg_doc_len or 1.0)))
                score += idf * (tf * (k1 + 1.0)) / denom

            if source_hint and doc.metadata.get("source", "").startswith(source_hint):
                score *= 1.35

            if score > 0:
                scored.append((score, doc))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [
            RetrievedChunk(
                source=str(doc.metadata.get("source", "unknown")),
                section=str(doc.metadata.get("section", "Overview")),
                content=doc.page_content,
                score=round(score, 4),
            )
            for score, doc in scored[:top_k]
        ]

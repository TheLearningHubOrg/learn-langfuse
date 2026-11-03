"""Deterministic online evaluators that run on every request.

Each returns a score in the shape ``Langfuse.create_score`` accepts. Cheap checks
like these run inline; expensive LLM-as-a-judge evaluators run asynchronously in
Langfuse itself (see Stage 5).
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal

from app.retriever import tokenize

_CITATION = re.compile(r"\[([a-z]+-\d+)\]")


@dataclass(frozen=True)
class Score:
    name: str
    value: float | str
    data_type: Literal["NUMERIC", "BOOLEAN", "CATEGORICAL"]
    comment: str | None = None


def groundedness(answer: str, contexts: list[str]) -> Score:
    """Share of answer words that appear in the retrieved context (0..1)."""
    answer_words = tokenize(_CITATION.sub("", answer))
    if not answer_words:
        return Score("groundedness", 0.0, "NUMERIC", "empty answer")
    context_words: set[str] = set()
    for text in contexts:
        context_words |= tokenize(text)
    value = round(len(answer_words & context_words) / len(answer_words), 4)
    return Score("groundedness", value, "NUMERIC")


def cites_sources(answer: str, allowed_ids: list[str]) -> Score:
    """BOOLEAN: at least one citation, and every citation points at a retrieved doc."""
    cited = _CITATION.findall(answer)
    ok = bool(cited) and all(doc_id in allowed_ids for doc_id in cited)
    comment = None if ok else f"cited={cited} allowed={allowed_ids}"
    return Score("cites-sources", 1.0 if ok else 0.0, "BOOLEAN", comment)


def answer_type(finish_reason: str) -> Score:
    """CATEGORICAL: whether the assistant answered or handed off to a human."""
    return Score("answer-type", "handoff" if finish_reason == "no_context" else "answered", "CATEGORICAL")

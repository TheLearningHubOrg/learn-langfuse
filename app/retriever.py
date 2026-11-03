"""A tiny keyword retriever over the bundled knowledge base.

It stands in for a vector store so the starter runs offline. The tracing code
around it is identical to what you would write for pgvector, Qdrant or similar.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

KB_PATH = Path(__file__).resolve().parent.parent / "data" / "kb.json"
_WORD = re.compile(r"[a-z0-9]+")
_STOP = frozenset(
    "a an and are as at be by can do does for from how i in is it my of on or the to what when with you your".split()
)


@dataclass(frozen=True)
class Doc:
    id: str
    title: str
    text: str


def tokenize(text: str) -> set[str]:
    return {word for word in _WORD.findall(text.lower()) if word not in _STOP}


def load_docs(path: Path = KB_PATH) -> list[Doc]:
    return [Doc(**row) for row in json.loads(path.read_text(encoding="utf-8"))]


def retrieve(question: str, docs: list[Doc], k: int = 2) -> list[tuple[Doc, float]]:
    """Return up to ``k`` docs ranked by keyword overlap (Jaccard), dropping zero scores."""
    query = tokenize(question)
    if not query:
        return []
    scored = []
    for doc in docs:
        words = tokenize(doc.title + " " + doc.text)
        overlap = len(query & words)
        if overlap:
            scored.append((doc, round(overlap / len(query | words), 4)))
    scored.sort(key=lambda pair: (-pair[1], pair[0].id))
    return scored[:k]

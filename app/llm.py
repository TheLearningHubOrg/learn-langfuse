"""A deterministic stand-in for an LLM so tests and the Docker image run without API keys.

It "answers" by quoting the first sentence of each context document and citing it,
which is enough to exercise generations, usage, cost and evaluators end to end.
"""

from __future__ import annotations

from dataclasses import dataclass

from app.retriever import Doc


@dataclass(frozen=True)
class Completion:
    text: str
    model: str
    finish_reason: str


class FakeLLM:
    def __init__(self, model: str = "support-mini") -> None:
        self.model = model

    def complete(self, prompt: str, docs: list[Doc]) -> Completion:
        if not docs:
            return Completion(
                text="I could not find this in the help center. A support agent will follow up.",
                model=self.model,
                finish_reason="no_context",
            )
        parts = [f"{doc.text.split('. ')[0].rstrip('.')}. [{doc.id}]" for doc in docs]
        return Completion(text=" ".join(parts), model=self.model, finish_reason="stop")

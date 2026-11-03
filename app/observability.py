"""Langfuse client construction and score delivery.

One ``Langfuse`` client per process. ``@observe`` and ``get_client()`` find it
through the SDK's per-public-key singleton, so build it once at startup.
"""

from __future__ import annotations

from typing import Any, Protocol

from langfuse import Langfuse

from app.config import Settings
from app.evaluators import Score
from app.masking import mask


def build_langfuse(settings: Settings, **overrides: Any) -> Langfuse:
    """Create the process-wide client.

    Without keys we still register a client with tracing switched off. That keeps
    ``@observe`` silent instead of logging an authentication warning per call.
    ``overrides`` lets tests inject ``span_exporter`` and ``tracer_provider``.
    """
    enabled = settings.tracing_configured or "span_exporter" in overrides
    return Langfuse(
        public_key=settings.public_key or "pk-lf-disabled",
        secret_key=settings.secret_key or "sk-lf-disabled",
        base_url=settings.base_url,
        environment=settings.environment,
        release=settings.release,
        sample_rate=settings.sample_rate,
        tracing_enabled=enabled,
        mask=mask,
        **overrides,
    )


class ScoreSink(Protocol):
    def send(self, *, trace_id: str, score: Score, observation_id: str | None = None) -> None: ...


class LangfuseScoreSink:
    """Sends scores through the SDK's background score queue (flushed with the spans)."""

    def __init__(self, langfuse: Langfuse) -> None:
        self._langfuse = langfuse

    def send(self, *, trace_id: str, score: Score, observation_id: str | None = None) -> None:
        self._langfuse.create_score(
            name=score.name,
            value=score.value,
            data_type=score.data_type,
            comment=score.comment,
            trace_id=trace_id,
            observation_id=observation_id,
        )


class MemoryScoreSink:
    """Collects scores in a list. Used by the tests."""

    def __init__(self) -> None:
        self.sent: list[dict[str, Any]] = []

    def send(self, *, trace_id: str, score: Score, observation_id: str | None = None) -> None:
        self.sent.append({"trace_id": trace_id, "observation_id": observation_id, "score": score})

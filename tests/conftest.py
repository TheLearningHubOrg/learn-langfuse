"""Shared fixtures.

The Langfuse SDK keeps one client per public key per process, and ``@observe``
looks it up through ``get_client()``. So the whole test session uses exactly one
client, wired to an in-memory OpenTelemetry exporter instead of the network.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any

import pytest
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter

from app.config import Settings
from app.observability import build_langfuse

TEST_SETTINGS = Settings(
    port=8000,
    public_key="pk-lf-test",
    secret_key="sk-lf-test",
    base_url="http://127.0.0.1:9",  # nothing listens here; spans go to the in-memory exporter
    environment="test",
    release="test-release",
    sample_rate=1.0,
    model="support-mini",
)

_EXPORTER = InMemorySpanExporter()
_LANGFUSE = build_langfuse(TEST_SETTINGS, span_exporter=_EXPORTER, tracer_provider=TracerProvider(), flush_at=1)


@pytest.fixture
def langfuse():
    return _LANGFUSE


@pytest.fixture
def spans(langfuse) -> Iterator[Any]:
    """Call ``spans()`` after the code under test to get the finished spans by name."""
    _EXPORTER.clear()

    def collect() -> dict[str, Any]:
        langfuse.flush()
        return {span.name: span for span in _EXPORTER.get_finished_spans()}

    yield collect
    _EXPORTER.clear()


def attr_json(span: Any, key: str) -> Any:
    """Langfuse stores structured attributes as JSON strings."""
    return json.loads(span.attributes[key])

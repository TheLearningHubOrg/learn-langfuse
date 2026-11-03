from __future__ import annotations

from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.observability import MemoryScoreSink
from tests.conftest import TEST_SETTINGS


@pytest.fixture
def sink():
    return MemoryScoreSink()


@pytest.fixture
def client(langfuse, sink):
    # TestClient without a context manager skips lifespan, so the shared client is not shut down.
    return TestClient(create_app(settings=TEST_SETTINGS, langfuse=langfuse, score_sink=sink))


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "tracing": True, "environment": "test"}


def test_ask_returns_answer_sources_and_trace_id(client, spans):
    response = client.post("/ask", json={"question": "How do refunds work?", "user_id": "u-1"})
    assert response.status_code == 200
    body = response.json()
    assert "billing-02" in body["sources"]
    assert "[billing-02]" in body["answer"]
    assert len(body["trace_id"]) == 32
    assert {s["name"] for s in body["scores"]} == {"groundedness", "cites-sources", "answer-type"}
    assert "support-request" in spans()


def test_ask_validates_input(client):
    assert client.post("/ask", json={"question": "hi"}).status_code == 422
    assert client.post("/ask", json={}).status_code == 422


def test_feedback_becomes_boolean_score(client, sink):
    trace_id = "a" * 32
    response = client.post("/feedback", json={"trace_id": trace_id, "helpful": False, "comment": "wrong plan"})
    assert response.status_code == 202
    assert response.json() == {"recorded": True}
    score = sink.sent[-1]["score"]
    assert (score.name, score.value, score.data_type, score.comment) == ("user-feedback", 0.0, "BOOLEAN", "wrong plan")


def test_feedback_rejects_malformed_trace_id(client):
    response = client.post("/feedback", json={"trace_id": "not-a-trace", "helpful": True})
    assert response.status_code == 422


def test_feedback_without_tracing_is_not_recorded(langfuse):
    settings = replace(TEST_SETTINGS, public_key=None, secret_key=None)
    client = TestClient(create_app(settings=settings, langfuse=langfuse))
    assert client.get("/health").json()["tracing"] is False
    response = client.post("/feedback", json={"trace_id": "b" * 32, "helpful": True})
    assert response.json() == {"recorded": False}

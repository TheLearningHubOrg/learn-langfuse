"""The trace tree is the contract: these tests pin its shape and attributes."""

from __future__ import annotations

from app.llm import FakeLLM
from app.observability import MemoryScoreSink
from app.pipeline import SupportAssistant
from app.retriever import load_docs
from tests.conftest import attr_json


def make_assistant(langfuse, sink=None):
    return SupportAssistant(langfuse=langfuse, docs=load_docs(), llm=FakeLLM("support-mini"), score_sink=sink)


def test_trace_tree_has_root_and_three_children(langfuse, spans):
    result = make_assistant(langfuse).answer("How do I get a refund?", user_id="u-1", session_id="s-1")
    by_name = spans()

    assert set(by_name) == {"support-request", "retrieve-docs", "generate-answer", "output-guardrail"}
    root = by_name["support-request"]
    assert root.parent is None
    for child in ("retrieve-docs", "generate-answer", "output-guardrail"):
        assert by_name[child].parent.span_id == root.context.span_id
        assert by_name[child].context.trace_id == root.context.trace_id
    assert result.trace_id == format(root.context.trace_id, "032x")


def test_observation_types_are_set(langfuse, spans):
    make_assistant(langfuse).answer("How do I export notes?")
    by_name = spans()
    types = {name: span.attributes["langfuse.observation.type"] for name, span in by_name.items()}
    assert types == {
        "support-request": "agent",
        "retrieve-docs": "retriever",
        "generate-answer": "generation",
        "output-guardrail": "guardrail",
    }


def test_trace_attributes_propagate_to_every_observation(langfuse, spans):
    make_assistant(langfuse).answer("How do I share a notebook?", user_id="u-42", session_id="chat-7")
    for span in spans().values():
        assert span.attributes["user.id"] == "u-42"
        assert span.attributes["session.id"] == "chat-7"
        assert span.attributes["langfuse.trace.tags"] == ("support",)


def test_generation_records_model_usage_and_cost(langfuse, spans):
    make_assistant(langfuse).answer("How do I change my plan?")
    gen = spans()["generate-answer"]

    assert gen.attributes["langfuse.observation.model.name"] == "support-mini"
    usage = attr_json(gen, "langfuse.observation.usage_details")
    cost = attr_json(gen, "langfuse.observation.cost_details")
    assert usage["total"] == usage["input"] + usage["output"] > 0
    assert cost["total"] > 0
    assert attr_json(gen, "langfuse.observation.metadata.finish_reason") == "stop"


def test_mask_redacts_pii_before_export(langfuse, spans):
    make_assistant(langfuse).answer("My email is jane.doe@example.com, how do I turn on two-factor?")
    root = spans()["support-request"]
    raw_input = root.attributes["langfuse.observation.input"]
    assert "jane.doe@example.com" not in raw_input
    assert "[EMAIL]" in raw_input


def test_scores_target_trace_and_generation(langfuse, spans):
    sink = MemoryScoreSink()
    result = make_assistant(langfuse, sink).answer("How do refunds work?")
    gen = spans()["generate-answer"]

    sent = {item["score"].name: item for item in sink.sent}
    assert set(sent) == {"groundedness", "cites-sources", "answer-type"}
    assert all(item["trace_id"] == result.trace_id for item in sink.sent)
    assert sent["groundedness"]["observation_id"] == format(gen.context.span_id, "016x")
    assert sent["cites-sources"]["observation_id"] is None
    assert sent["cites-sources"]["score"].value == 1.0


def test_unanswerable_question_hands_off(langfuse, spans):
    result = make_assistant(langfuse).answer("zzzz qqqq")
    assert result.sources == []
    assert {s.name: s.value for s in result.scores}["answer-type"] == "handoff"
    assert spans()["output-guardrail"].attributes.get("langfuse.observation.level") is None

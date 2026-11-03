"""Pure-function tests: no tracing involved."""

from __future__ import annotations

import pytest

from app.config import load_settings
from app.evaluators import answer_type, cites_sources, groundedness
from app.masking import mask, redact_text
from app.pricing import cost_details, count_tokens, usage_details
from app.prompts import FALLBACKS, compile_template, resolve_prompt, variables
from app.retriever import load_docs, retrieve, tokenize


class TestMasking:
    @pytest.mark.parametrize(
        ("raw", "expected"),
        [
            ("mail me at a.b+c@example.co.uk", "mail me at [EMAIL]"),
            ("card 4242 4242 4242 4242 please", "card [CARD] please"),
            ("key sk-lf-1234abcd-5678", "key [SECRET]"),
            ("call +1 415-555-0100", "call [PHONE]"),
            ("nothing to hide", "nothing to hide"),
        ],
    )
    def test_redact_text(self, raw, expected):
        assert redact_text(raw) == expected

    def test_mask_recurses_into_containers(self):
        data = {"q": "a@b.io", "history": [{"content": "x@y.dev"}], "n": 3}
        assert mask(data=data) == {"q": "[EMAIL]", "history": [{"content": "[EMAIL]"}], "n": 3}


class TestPricing:
    def test_count_tokens(self):
        assert count_tokens("") == 0
        assert count_tokens("hi") == 1
        assert count_tokens("x" * 400) == 100

    def test_usage_uses_langfuse_keys(self):
        usage = usage_details("x" * 40, "y" * 8)
        assert usage == {"input": 10, "output": 2, "total": 12}

    def test_cost_details(self):
        cost = cost_details("support-mini", {"input": 1_000_000, "output": 1_000_000})
        assert cost == {"input": 0.15, "output": 0.6, "total": 0.75}

    def test_unknown_model_raises(self):
        with pytest.raises(KeyError):
            cost_details("mystery", {"input": 1})


class TestPrompts:
    def test_variables_in_order(self):
        assert variables(FALLBACKS["support-answer"]) == ["product", "context", "question"]

    def test_compile_leaves_unknown_variables(self):
        assert compile_template("{{ a }} and {{b}}", a=1) == "1 and {{b}}"

    def test_resolve_without_langfuse_uses_fallback(self):
        prompt = resolve_prompt("support-answer", None, product="P", context="C", question="Q?")
        assert prompt.is_fallback and prompt.version is None
        assert "support assistant for P" in prompt.text and prompt.text.endswith("Question: Q?")

    def test_resolve_with_client_uses_fetched_prompt(self):
        class FakePrompt:
            is_fallback = False
            version = 7

            def compile(self, **values):
                return f"v7 {values['question']}"

        class FakeLangfuse:
            def get_prompt(self, name, **kwargs):
                assert kwargs["label"] == "production" and kwargs["fallback"]
                return FakePrompt()

        prompt = resolve_prompt("support-answer", FakeLangfuse(), question="Q?")
        assert (prompt.text, prompt.version, prompt.is_fallback) == ("v7 Q?", 7, False)


class TestRetriever:
    def test_tokenize_drops_stopwords(self):
        assert tokenize("How do I export my notes?") == {"export", "notes"}

    def test_ranks_relevant_doc_first(self):
        hits = retrieve("export notes as pdf", load_docs())
        assert hits[0][0].id == "export-01"

    def test_no_overlap_returns_nothing(self):
        assert retrieve("zzzz", load_docs()) == []


class TestEvaluators:
    def test_groundedness(self):
        assert groundedness("refunds annual plans", ["Quillpad refunds annual plans"]).value == 1.0
        assert groundedness("bananas", ["Quillpad refunds"]).value == 0.0

    def test_cites_sources(self):
        assert cites_sources("x [billing-02]", ["billing-02"]).value == 1.0
        assert cites_sources("x [sync-01]", ["billing-02"]).value == 0.0
        assert cites_sources("no citation", ["billing-02"]).value == 0.0

    def test_answer_type(self):
        assert answer_type("no_context").value == "handoff"
        assert answer_type("stop").value == "answered"


def test_settings_prefer_base_url_over_host():
    settings = load_settings({"LANGFUSE_HOST": "http://old", "LANGFUSE_BASE_URL": "http://new"})
    assert settings.base_url == "http://new"
    assert load_settings({"LANGFUSE_HOST": "http://old"}).base_url == "http://old"
    assert not load_settings({}).tracing_configured

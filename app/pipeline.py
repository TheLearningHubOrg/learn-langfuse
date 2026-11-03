"""The traced request path: retrieve, prompt, generate, guardrail, score.

Trace shape produced for one question:

    support-request (agent)            user.id, session.id, tags, trace name
      retrieve-docs (retriever)        created by @observe
      generate-answer (generation)     model, usage_details, cost_details, prompt link
      output-guardrail (guardrail)     level=WARNING when it redacts
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from langfuse import Langfuse, get_client, observe, propagate_attributes
from opentelemetry import trace

from app.evaluators import Score, answer_type, cites_sources, groundedness
from app.llm import FakeLLM
from app.masking import redact_text
from app.observability import ScoreSink
from app.pricing import cost_details, usage_details
from app.prompts import resolve_prompt
from app.retriever import Doc, retrieve


@observe(name="retrieve-docs", as_type="retriever")
def retrieve_docs(question: str, docs: list[Doc], k: int = 2) -> list[dict[str, Any]]:
    """The arguments become the observation input and the return value its output."""
    return [
        {"id": doc.id, "title": doc.title, "text": doc.text, "score": score}
        for doc, score in retrieve(question, docs, k)
    ]


@observe(name="output-guardrail", as_type="guardrail")
def output_guardrail(text: str) -> str:
    cleaned = redact_text(text)
    if cleaned != text:
        get_client().update_current_span(level="WARNING", status_message="redacted PII from model output")
    return cleaned


@dataclass
class AnswerResult:
    answer: str
    sources: list[str]
    trace_id: str | None
    scores: list[Score] = field(default_factory=list)


class SupportAssistant:
    def __init__(
        self,
        langfuse: Langfuse,
        docs: list[Doc],
        llm: FakeLLM,
        score_sink: ScoreSink | None = None,
        prompt_source: Langfuse | None = None,
    ) -> None:
        self.langfuse = langfuse
        self.docs = docs
        self.llm = llm
        self.score_sink = score_sink
        # Pass the client here to load prompts from Langfuse; None uses the local fallbacks.
        self.prompt_source = prompt_source

    def answer(self, question: str, *, user_id: str | None = None, session_id: str | None = None) -> AnswerResult:
        lf = self.langfuse
        # Trace-level attributes first, so every observation below inherits them.
        with propagate_attributes(
            user_id=user_id, session_id=session_id, tags=["support"], trace_name="support-request"
        ):
            with lf.start_as_current_observation(
                name="support-request", as_type="agent", input={"question": question}
            ) as root:
                hits = retrieve_docs(question, self.docs)
                docs = [Doc(id=h["id"], title=h["title"], text=h["text"]) for h in hits]
                context = "\n".join(f"[{d.id}] {d.text}" for d in docs) or "(no matching articles)"
                prompt = resolve_prompt(
                    "support-answer", self.prompt_source, product="Quillpad", context=context, question=question
                )

                with lf.start_as_current_observation(
                    name="generate-answer",
                    as_type="generation",
                    model=self.llm.model,
                    model_parameters={"temperature": 0.0},
                    input=[{"role": "user", "content": prompt.text}],
                    prompt=prompt.client,
                ) as generation:
                    completion = self.llm.complete(prompt.text, docs)
                    usage = usage_details(prompt.text, completion.text)
                    generation.update(
                        output=completion.text,
                        usage_details=usage,
                        cost_details=cost_details(completion.model, usage),
                        metadata={"finish_reason": completion.finish_reason, "prompt_fallback": prompt.is_fallback},
                    )

                answer = output_guardrail(completion.text)
                sources = [d.id for d in docs]
                root.update(output={"answer": answer, "sources": sources})
                # An unsampled trace still has an id but is never exported; do not hand it out.
                trace_id = lf.get_current_trace_id() if trace.get_current_span().is_recording() else None
                generation_id = generation.id

        scores = [
            groundedness(answer, [d.text for d in docs]),
            cites_sources(answer, sources),
            answer_type(completion.finish_reason),
        ]
        if self.score_sink is not None and trace_id:
            for score in scores:
                # groundedness describes the generation; the other two describe the whole trace
                target = generation_id if score.name == "groundedness" else None
                self.score_sink.send(trace_id=trace_id, score=score, observation_id=target)
        return AnswerResult(answer=answer, sources=sources, trace_id=trace_id, scores=scores)

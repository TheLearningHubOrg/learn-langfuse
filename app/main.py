"""FastAPI entry point: /health, /ask and /feedback.

Run with the app factory so the Langfuse client is created once, in the server
process, and never as an import side effect:

    uvicorn --factory app.main:create_app --host 0.0.0.0 --port 8000
"""

from __future__ import annotations

import re
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Literal

from fastapi import FastAPI, HTTPException
from langfuse import Langfuse
from pydantic import BaseModel, Field

from app.config import Settings, load_settings
from app.evaluators import Score
from app.llm import FakeLLM
from app.observability import LangfuseScoreSink, ScoreSink, build_langfuse
from app.pipeline import SupportAssistant
from app.retriever import load_docs

TRACE_ID = re.compile(r"^[0-9a-f]{32}$")


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    user_id: str | None = Field(default=None, max_length=200)
    session_id: str | None = Field(default=None, max_length=200)


class ScoreOut(BaseModel):
    name: str
    value: float | str
    data_type: Literal["NUMERIC", "BOOLEAN", "CATEGORICAL"]


class AskResponse(BaseModel):
    answer: str
    sources: list[str]
    trace_id: str | None
    scores: list[ScoreOut]


class FeedbackRequest(BaseModel):
    trace_id: str
    helpful: bool
    comment: str | None = Field(default=None, max_length=1000)


def create_app(
    settings: Settings | None = None,
    langfuse: Langfuse | None = None,
    score_sink: ScoreSink | None = None,
) -> FastAPI:
    settings = settings or load_settings()
    client = langfuse or build_langfuse(settings)
    sink = score_sink or (LangfuseScoreSink(client) if settings.tracing_configured else None)
    assistant = SupportAssistant(
        langfuse=client,
        docs=load_docs(),
        llm=FakeLLM(settings.model),
        score_sink=sink,
        prompt_source=client if settings.tracing_configured else None,
    )

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        yield
        # Spans and scores are batched in background threads; flush them before exit.
        client.shutdown()

    app = FastAPI(title="learn-langfuse support assistant", version="1.0.0", lifespan=lifespan)

    @app.get("/health")
    def health() -> dict[str, object]:
        return {"status": "ok", "tracing": settings.tracing_configured, "environment": settings.environment}

    @app.post("/ask", response_model=AskResponse)
    def ask(body: AskRequest) -> AskResponse:
        result = assistant.answer(body.question, user_id=body.user_id, session_id=body.session_id)
        return AskResponse(
            answer=result.answer,
            sources=result.sources,
            trace_id=result.trace_id,
            scores=[ScoreOut(name=s.name, value=s.value, data_type=s.data_type) for s in result.scores],
        )

    @app.post("/feedback", status_code=202)
    def feedback(body: FeedbackRequest) -> dict[str, bool]:
        if not TRACE_ID.match(body.trace_id):
            raise HTTPException(status_code=422, detail="trace_id must be 32 lowercase hex characters")
        if sink is None:
            return {"recorded": False}
        sink.send(
            trace_id=body.trace_id,
            score=Score("user-feedback", 1.0 if body.helpful else 0.0, "BOOLEAN", body.comment),
        )
        return {"recorded": True}

    return app

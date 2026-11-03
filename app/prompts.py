"""Prompt templates with Langfuse-style ``{{variable}}`` placeholders.

In production the template comes from Langfuse prompt management
(``langfuse.get_prompt(name, label="production", fallback=...)``). The local
``FALLBACKS`` are what the app uses when Langfuse is unreachable or not configured,
so a prompt outage can never take the API down.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any

FALLBACKS: dict[str, str] = {
    "support-answer": (
        "You are a support assistant for {{product}}.\n"
        "Answer only from the context. Cite sources as [doc-id].\n"
        "Context:\n{{context}}\n\nQuestion: {{question}}"
    ),
}

_VAR = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")


def variables(template: str) -> list[str]:
    """Variable names in order of first appearance."""
    seen: list[str] = []
    for name in _VAR.findall(template):
        if name not in seen:
            seen.append(name)
    return seen


def compile_template(template: str, **values: Any) -> str:
    """Replace known variables; leave unknown ones untouched, as Langfuse does."""

    def replace(match: re.Match[str]) -> str:
        name = match.group(1)
        return str(values[name]) if name in values else match.group(0)

    return _VAR.sub(replace, template)


@dataclass(frozen=True)
class ResolvedPrompt:
    name: str
    text: str
    version: int | None
    is_fallback: bool
    client: Any = None  # langfuse PromptClient when fetched from Langfuse


def resolve_prompt(name: str, langfuse: Any | None = None, label: str = "production", **values: Any) -> ResolvedPrompt:
    """Fetch from Langfuse when a client is given, otherwise use the local fallback."""
    if langfuse is not None:
        prompt = langfuse.get_prompt(name, label=label, fallback=FALLBACKS[name], cache_ttl_seconds=300)
        return ResolvedPrompt(
            name=name,
            text=prompt.compile(**values),
            version=None if prompt.is_fallback else prompt.version,
            is_fallback=prompt.is_fallback,
            client=None if prompt.is_fallback else prompt,
        )
    return ResolvedPrompt(name=name, text=compile_template(FALLBACKS[name], **values), version=None, is_fallback=True)

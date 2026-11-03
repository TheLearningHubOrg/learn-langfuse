"""PII masking applied by the Langfuse SDK before any data leaves the process.

Langfuse calls ``mask(data=...)`` for every input, output and metadata value set
through the SDK. The function must be fast, pure and must never raise.
"""

from __future__ import annotations

import re
from typing import Any

_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[EMAIL]"),
    (re.compile(r"\b\d(?:[ -]?\d){12,15}\b"), "[CARD]"),
    (re.compile(r"\b(?:sk|pk)-[A-Za-z0-9-]{8,}\b"), "[SECRET]"),
    (re.compile(r"\+?\d{1,3}[ .-]?\(?\d{3}\)?[ .-]?\d{3}[ .-]?\d{4}\b"), "[PHONE]"),
]


def redact_text(text: str) -> str:
    for pattern, replacement in _RULES:
        text = pattern.sub(replacement, text)
    return text


def mask(*, data: Any, **_: Any) -> Any:
    """Recursively redact strings inside dicts, lists and tuples."""
    try:
        if isinstance(data, str):
            return redact_text(data)
        if isinstance(data, dict):
            return {key: mask(data=value) for key, value in data.items()}
        if isinstance(data, (list, tuple)):
            return [mask(data=value) for value in data]
        return data
    except Exception:  # a masking bug must never leak raw data or crash the request
        return "[MASKING_FAILED]"

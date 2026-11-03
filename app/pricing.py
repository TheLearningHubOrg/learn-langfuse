"""Token counting and cost calculation.

Langfuse can infer cost from its model-price table, but only for models it
knows. For a private or fine-tuned model you either add a model definition in
the Langfuse UI or send ``cost_details`` yourself, which is what this module does.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    input_per_million: float
    output_per_million: float


# USD per one million tokens. Illustrative numbers for the offline models.
PRICES: dict[str, Price] = {
    "support-mini": Price(input_per_million=0.15, output_per_million=0.60),
    "support-large": Price(input_per_million=2.50, output_per_million=10.00),
}


def count_tokens(text: str) -> int:
    """Rough token estimate: about 4 characters per token, never zero for non-empty text."""
    if not text:
        return 0
    return max(1, round(len(text) / 4))


def usage_details(prompt: str, completion: str) -> dict[str, int]:
    """Usage in the key names Langfuse expects: input, output, total."""
    inp, out = count_tokens(prompt), count_tokens(completion)
    return {"input": inp, "output": out, "total": inp + out}


def cost_details(model: str, usage: dict[str, int]) -> dict[str, float]:
    """Cost in USD with the same keys as ``usage_details``."""
    price = PRICES.get(model)
    if price is None:
        raise KeyError(f"no price configured for model {model!r}")
    inp = usage.get("input", 0) * price.input_per_million / 1_000_000
    out = usage.get("output", 0) * price.output_per_million / 1_000_000
    return {"input": round(inp, 10), "output": round(out, 10), "total": round(inp + out, 10)}

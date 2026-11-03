"""Settings read from the environment once, at startup."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    port: int
    public_key: str | None
    secret_key: str | None
    base_url: str
    environment: str
    release: str
    sample_rate: float
    model: str

    @property
    def tracing_configured(self) -> bool:
        """Tracing is on only when both keys are present."""
        return bool(self.public_key and self.secret_key)


def load_settings(env: dict[str, str] | None = None) -> Settings:
    env = dict(os.environ if env is None else env)
    return Settings(
        port=int(env.get("PORT", "8000")),
        public_key=env.get("LANGFUSE_PUBLIC_KEY") or None,
        secret_key=env.get("LANGFUSE_SECRET_KEY") or None,
        # LANGFUSE_HOST is the older name; the SDK still accepts it.
        base_url=env.get("LANGFUSE_BASE_URL") or env.get("LANGFUSE_HOST") or "https://cloud.langfuse.com",
        environment=env.get("LANGFUSE_TRACING_ENVIRONMENT", "development"),
        release=env.get("LANGFUSE_RELEASE", "local"),
        sample_rate=float(env.get("LANGFUSE_SAMPLE_RATE", "1.0")),
        model=env.get("APP_MODEL", "support-mini"),
    )

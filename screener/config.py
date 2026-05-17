from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Settings:
    parasail_api_key: str
    parasail_base_url: str
    parasail_model: str
    max_chars_per_chunk: int
    chunk_overlap_chars: int
    request_timeout_seconds: float
    max_retries: int

    @property
    def api_key_configured(self) -> bool:
        return bool(self.parasail_api_key.strip())

    @property
    def model_configured(self) -> bool:
        return bool(self.parasail_model.strip())

    def redacted_api_key(self) -> str:
        if not self.parasail_api_key:
            return "not set"
        if len(self.parasail_api_key) <= 8:
            return "********"
        return f"{self.parasail_api_key[:4]}...{self.parasail_api_key[-4:]}"


def _int_env(name: str, default: int) -> int:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    return int(raw)


def _float_env(name: str, default: float) -> float:
    raw = os.getenv(name)
    if raw is None or raw == "":
        return default
    return float(raw)


def load_settings() -> Settings:
    load_dotenv()
    max_chars = _int_env("MAX_CHARS_PER_CHUNK", 3500)
    overlap = _int_env("CHUNK_OVERLAP_CHARS", 300)
    if overlap >= max_chars:
        overlap = max(0, max_chars // 10)

    return Settings(
        parasail_api_key=os.getenv("PARASAIL_API_KEY", ""),
        parasail_base_url=os.getenv("PARASAIL_BASE_URL", "https://api.parasail.io/v1"),
        parasail_model=os.getenv("PARASAIL_MODEL", ""),
        max_chars_per_chunk=max_chars,
        chunk_overlap_chars=overlap,
        request_timeout_seconds=_float_env("REQUEST_TIMEOUT_SECONDS", 90),
        max_retries=_int_env("MAX_RETRIES", 1),
    )

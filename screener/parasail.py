from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

from openai import OpenAI

from screener.config import Settings
from screener.storage import utc_now_iso


PROMPT_NAME = "relevance_v1"


RELEVANCE_SYSTEM_PROMPT = """You are a careful document screening assistant.
Classify whether this document chunk is relevant to the review scope.
Return a concise answer with the first line exactly one of:
RELEVANT
NOT_RELEVANT
UNCERTAIN

Then add one short reason."""


def build_relevance_messages(chunk_text: str, review_scope: str) -> list[dict[str, str]]:
    scope = review_scope.strip() or "Identify whether the document contains information that would be useful for a general document review."
    return [
        {"role": "system", "content": RELEVANCE_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Review scope:\n{scope}\n\n"
                f"Document chunk:\n{chunk_text}\n\n"
                "Classify this chunk."
            ),
        },
    ]


def parse_label(response_text: str | None) -> str | None:
    if not response_text:
        return None
    first_line = response_text.strip().splitlines()[0].strip().upper()
    if "NOT_RELEVANT" in first_line or "NOT RELEVANT" in first_line:
        return "NOT_RELEVANT"
    if "RELEVANT" in first_line:
        return "RELEVANT"
    if "UNCERTAIN" in first_line:
        return "UNCERTAIN"
    upper = response_text.upper()
    if "NOT_RELEVANT" in upper or "NOT RELEVANT" in upper:
        return "NOT_RELEVANT"
    if "RELEVANT" in upper:
        return "RELEVANT"
    if "UNCERTAIN" in upper:
        return "UNCERTAIN"
    return None


@dataclass(frozen=True)
class ParasailRequestContext:
    run_id: str
    document_id: str
    filename: str
    chunk_index: int
    chunk_char_count: int


class ParasailClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.client = OpenAI(
            api_key=settings.parasail_api_key,
            base_url=settings.parasail_base_url,
            timeout=settings.request_timeout_seconds,
        )

    def list_models(self) -> list[dict[str, Any]]:
        response = self.client.models.list()
        models: list[dict[str, Any]] = []
        for model in response.data:
            if hasattr(model, "model_dump"):
                models.append(model.model_dump())
            else:
                models.append({"id": getattr(model, "id", str(model))})
        return sorted(models, key=lambda item: item.get("id", ""))

    def screen_relevance(
        self,
        context: ParasailRequestContext,
        chunk_text: str,
        review_scope: str,
    ) -> dict[str, Any]:
        messages = build_relevance_messages(chunk_text, review_scope)
        start_timestamp = utc_now_iso()
        start = time.perf_counter()
        retry_count = 0
        response_text: str | None = None
        error_type: str | None = None
        error_message: str | None = None
        success = False

        for attempt in range(self.settings.max_retries + 1):
            retry_count = attempt
            try:
                response = self.client.chat.completions.create(
                    model=self.settings.parasail_model,
                    messages=messages,
                    temperature=0,
                )
                response_text = response.choices[0].message.content or ""
                success = True
                error_type = None
                error_message = None
                break
            except Exception as exc:  # Provider SDK exceptions vary by status/error type.
                error_type = exc.__class__.__name__
                error_message = str(exc)
                if attempt < self.settings.max_retries:
                    time.sleep(min(2**attempt, 4))

        end_timestamp = utc_now_iso()
        latency_ms = round((time.perf_counter() - start) * 1000)
        output_label = parse_label(response_text)

        return {
            "run_id": context.run_id,
            "document_id": context.document_id,
            "filename": context.filename,
            "chunk_index": context.chunk_index,
            "prompt_name": PROMPT_NAME,
            "model": self.settings.parasail_model,
            "request_body": {
                "model": self.settings.parasail_model,
                "messages": messages,
                "temperature": 0,
            },
            "start_timestamp": start_timestamp,
            "end_timestamp": end_timestamp,
            "latency_ms": latency_ms,
            "success_boolean": success,
            "error_type": error_type,
            "error_message": error_message,
            "retry_count": retry_count,
            "response_text": response_text if success else None,
            "raw_response_path": None,
            "chunk_char_count": context.chunk_char_count,
            "output_label": output_label,
        }

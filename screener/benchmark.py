from __future__ import annotations

import statistics
import time
import uuid
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from screener.chunking import chunk_text
from screener.config import Settings
from screener.parasail import ParasailClient, ParasailRequestContext
from screener.storage import RUNS_DIR, append_jsonl, utc_now_iso, write_json


def make_run_id(prefix: str = "run") -> str:
    return f"{prefix}_{utc_now_iso().replace(':', '').replace('+', 'Z')}_{uuid.uuid4().hex[:8]}"


def aggregate_document_label(records: list[dict[str, Any]]) -> str:
    labels = [record.get("output_label") for record in records if record.get("success_boolean")]
    if "RELEVANT" in labels:
        return "relevant"
    counts = Counter(labels)
    if counts.get("NOT_RELEVANT", 0) > 0 and counts.get("NOT_RELEVANT", 0) >= counts.get("UNCERTAIN", 0):
        return "not_relevant"
    return "uncertain"


def percentile(values: list[float], p: float) -> float:
    if not values:
        return 0
    sorted_values = sorted(values)
    index = min(len(sorted_values) - 1, max(0, round((len(sorted_values) - 1) * p)))
    return round(sorted_values[index], 2)


def summarize_records(
    *,
    benchmark_name: str,
    run_id: str,
    model: str,
    started_at: float,
    records: list[dict[str, Any]],
    document_count: int,
    notes: str = "",
    labels_changed_across_runs: bool | None = None,
) -> dict[str, Any]:
    latencies = [float(record.get("latency_ms") or 0) for record in records]
    success_count = sum(1 for record in records if record.get("success_boolean"))
    failure_count = len(records) - success_count
    summary = {
        "run_id": run_id,
        "benchmark_name": benchmark_name,
        "run_timestamp": utc_now_iso(),
        "model": model,
        "document_count": document_count,
        "total_chunk_count": len(records),
        "total_runtime_seconds": round(time.perf_counter() - started_at, 2),
        "request_count": len(records),
        "success_count": success_count,
        "failure_count": failure_count,
        "failure_rate": round(failure_count / len(records), 4) if records else 0,
        "average_latency_ms": round(statistics.mean(latencies), 2) if latencies else 0,
        "p50_latency_ms": percentile(latencies, 0.5),
        "p95_latency_ms": percentile(latencies, 0.95),
        "max_latency_ms": max(latencies) if latencies else 0,
        "retry_total": sum(int(record.get("retry_count") or 0) for record in records),
        "labels_changed_across_runs": labels_changed_across_runs,
        "notes": notes,
    }
    write_json(RUNS_DIR / f"{run_id}_summary.json", summary)
    return summary


def run_screening(
    *,
    documents: list[dict[str, Any]],
    settings: Settings,
    review_scope: str,
    benchmark_name: str,
    notes: str = "",
    run_id: str | None = None,
) -> dict[str, Any]:
    run_id = run_id or make_run_id(benchmark_name)
    started_at = time.perf_counter()
    request_log_path = RUNS_DIR / f"{run_id}_requests.jsonl"
    client = ParasailClient(settings)
    records: list[dict[str, Any]] = []
    document_results: list[dict[str, Any]] = []

    for document in documents:
        chunks = chunk_text(
            document["text"],
            max_chars=settings.max_chars_per_chunk,
            overlap_chars=settings.chunk_overlap_chars,
        )
        doc_records: list[dict[str, Any]] = []
        for chunk in chunks:
            context = ParasailRequestContext(
                run_id=run_id,
                document_id=document["document_id"],
                filename=document["filename"],
                chunk_index=chunk.chunk_index,
                chunk_char_count=chunk.chunk_char_count,
            )
            record = client.screen_relevance(context, chunk.text, review_scope)
            append_jsonl(request_log_path, record)
            records.append(record)
            doc_records.append(record)

        document_results.append(
            {
                "document_id": document["document_id"],
                "filename": document["filename"],
                "chunk_count": len(chunks),
                "document_label": aggregate_document_label(doc_records),
                "success_count": sum(1 for record in doc_records if record.get("success_boolean")),
                "failure_count": sum(1 for record in doc_records if not record.get("success_boolean")),
                "total_latency_ms": sum(int(record.get("latency_ms") or 0) for record in doc_records),
            }
        )

    summary = summarize_records(
        benchmark_name=benchmark_name,
        run_id=run_id,
        model=settings.parasail_model,
        started_at=started_at,
        records=records,
        document_count=len(documents),
        notes=notes,
    )
    write_json(
        RUNS_DIR / f"{run_id}_results.json",
        {
            "run_id": run_id,
            "summary": summary,
            "documents": document_results,
        },
    )
    return {
        "run_id": run_id,
        "request_log_path": str(request_log_path),
        "summary": summary,
        "documents": document_results,
        "records": records,
    }


def run_repeated_benchmark(
    *,
    documents: list[dict[str, Any]],
    settings: Settings,
    review_scope: str,
    repeats: int = 3,
) -> dict[str, Any]:
    parent_run_id = make_run_id("repeated_run_consistency")
    started_at = time.perf_counter()
    all_records: list[dict[str, Any]] = []
    child_results: list[dict[str, Any]] = []
    labels_by_document: dict[str, list[str]] = defaultdict(list)

    for repeat_index in range(repeats):
        result = run_screening(
            documents=documents,
            settings=settings,
            review_scope=review_scope,
            benchmark_name="repeated_run_consistency_child",
            notes=f"repeat {repeat_index + 1} of {repeats}",
            run_id=f"{parent_run_id}_r{repeat_index + 1}",
        )
        child_results.append(result)
        all_records.extend(result["records"])
        for doc_result in result["documents"]:
            labels_by_document[doc_result["document_id"]].append(doc_result["document_label"])

    labels_changed = any(len(set(labels)) > 1 for labels in labels_by_document.values())
    summary = summarize_records(
        benchmark_name="repeated_run_consistency",
        run_id=parent_run_id,
        model=settings.parasail_model,
        started_at=started_at,
        records=all_records,
        document_count=len(documents),
        notes=f"{repeats} sequential repeats over the same document set",
        labels_changed_across_runs=labels_changed,
    )
    write_json(
        RUNS_DIR / f"{parent_run_id}_results.json",
        {
            "run_id": parent_run_id,
            "summary": summary,
            "labels_by_document": labels_by_document,
            "child_run_ids": [result["run_id"] for result in child_results],
        },
    )
    return {
        "run_id": parent_run_id,
        "summary": summary,
        "labels_by_document": dict(labels_by_document),
        "child_results": child_results,
    }

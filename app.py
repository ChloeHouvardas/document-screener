from __future__ import annotations

import hashlib
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from screener.benchmark import run_repeated_benchmark, run_screening
from screener.chunking import chunk_text
from screener.config import load_settings
from screener.parsing import extract_text
from screener.storage import RUNS_DIR, ensure_data_dirs, save_upload, safe_filename, write_json


st.set_page_config(page_title="Parasail Document Screener", layout="wide")


LABEL_COLORS = {
    "RELEVANT": "green",
    "NOT_RELEVANT": "gray",
    "UNCERTAIN": "orange",
    "relevant": "green",
    "not_relevant": "gray",
    "uncertain": "orange",
}


def document_id_for(filename: str, content: bytes) -> str:
    digest = hashlib.sha256(content).hexdigest()[:12]
    return f"doc_{digest}_{safe_filename(filename)}"


def prepare_documents(uploaded_files: list[Any], settings: Any) -> list[dict[str, Any]]:
    documents: list[dict[str, Any]] = []
    for uploaded_file in uploaded_files:
        content = uploaded_file.getvalue()
        document_id = document_id_for(uploaded_file.name, content)
        uploaded_file.seek(0)
        path = save_upload(uploaded_file, document_id)
        text = extract_text(path, getattr(uploaded_file, "type", None))
        chunks = chunk_text(text, settings.max_chars_per_chunk, settings.chunk_overlap_chars)
        metadata = {
            "document_id": document_id,
            "filename": uploaded_file.name,
            "path": str(path),
            "text": text,
            "char_count": len(text),
            "chunk_count": len(chunks),
            "chunks": chunks,
        }
        write_json(
            RUNS_DIR / f"{document_id}_extracted.json",
            {
                "document_id": document_id,
                "filename": uploaded_file.name,
                "source_path": str(path),
                "char_count": len(text),
                "chunks": [chunk.to_dict() for chunk in chunks],
            },
        )
        documents.append(metadata)
    return documents


def get_records_for_document(result: dict[str, Any], document_id: str) -> list[dict[str, Any]]:
    return [record for record in result.get("records", []) if record.get("document_id") == document_id]


def count_labels(records: list[dict[str, Any]]) -> Counter:
    return Counter(record.get("output_label") or "NO_LABEL" for record in records if record.get("success_boolean"))


def label_badge(label: str) -> None:
    color = LABEL_COLORS.get(label, "blue")
    st.markdown(f":{color}-badge[{label}]")


def label_explanation(final_label: str, counts: Counter, failure_count: int) -> str:
    relevant = counts.get("RELEVANT", 0)
    not_relevant = counts.get("NOT_RELEVANT", 0)
    uncertain = counts.get("UNCERTAIN", 0) + counts.get("NO_LABEL", 0)
    if final_label == "relevant":
        reason = f"The document is marked relevant because at least one chunk was classified as RELEVANT ({relevant} relevant chunk{'s' if relevant != 1 else ''})."
    elif final_label == "not_relevant":
        reason = f"The document is marked not relevant because no chunks were classified as RELEVANT and NOT_RELEVANT was the strongest signal ({not_relevant} not relevant, {uncertain} uncertain)."
    else:
        reason = "The document is marked uncertain because the chunk-level evidence did not produce a clear relevant or not-relevant decision."
    if failure_count:
        reason += f" {failure_count} chunk request{'s' if failure_count != 1 else ''} failed, so review the debug logs before trusting the result."
    return reason


def extract_rationale(response_text: str | None) -> str:
    if not response_text:
        return ""
    lines = [line.strip() for line in response_text.splitlines() if line.strip()]
    if len(lines) <= 1:
        return ""
    return " ".join(lines[1:])[:240]


def chunk_preview(documents: list[dict[str, Any]], document_id: str, chunk_index: int) -> str:
    for document in documents:
        if document["document_id"] == document_id:
            for chunk in document["chunks"]:
                if chunk.chunk_index == chunk_index:
                    preview = " ".join(chunk.text.split())
                    return preview[:260] + ("..." if len(preview) > 260 else "")
    return ""


def interpret_summary(summary: dict[str, Any]) -> list[str]:
    interpretations: list[str] = []
    failure_rate = float(summary.get("failure_rate") or 0)
    retry_total = int(summary.get("retry_total") or 0)
    p50 = float(summary.get("p50_latency_ms") or 0)
    p95 = float(summary.get("p95_latency_ms") or 0)
    changed = summary.get("labels_changed_across_runs")

    if failure_rate == 0:
        interpretations.append("No failures observed.")
    elif failure_rate <= 0.05:
        interpretations.append("A small number of requests failed; inspect the debug logs.")
    else:
        interpretations.append("Failure rate is elevated for this workflow.")

    if retry_total == 0:
        interpretations.append("No retries were needed.")
    else:
        interpretations.append(f"{retry_total} retries occurred; check whether they cluster on specific chunks.")

    if p50 and p95:
        if p95 <= p50 * 2.5:
            interpretations.append("Latency looked relatively stable across requests.")
        else:
            interpretations.append("Tail latency was elevated compared with median latency.")

    if changed is False:
        interpretations.append("Repeated runs produced consistent document labels.")
    elif changed is True:
        interpretations.append("Repeated runs changed at least one document label.")

    return interpretations


def show_config_summary(settings: Any) -> None:
    st.markdown("This configuration controls the Parasail serverless calls and chunking behavior for this run.")
    cols = st.columns(5)
    cols[0].metric("Base URL", settings.parasail_base_url)
    cols[1].metric("Model", settings.parasail_model or "not set")
    cols[2].metric("Chunk size", settings.max_chars_per_chunk)
    cols[3].metric("Overlap", settings.chunk_overlap_chars)
    cols[4].metric("Max retries", settings.max_retries)


def show_prepared_documents(documents: list[dict[str, Any]]) -> None:
    st.markdown("These are the files that will be screened. Each chunk becomes one Parasail request.")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "filename": document["filename"],
                    "characters": document["char_count"],
                    "chunks": document["chunk_count"],
                }
                for document in documents
            ]
        ),
        use_container_width=True,
        hide_index=True,
    )
    with st.expander("Preview extracted text"):
        st.markdown("Use this to confirm the local extraction step produced readable text before sending chunks to Parasail.")
        for document in documents:
            st.markdown(f"**{document['filename']}**")
            st.text(document["text"][:2500] or "[no extracted text]")


def show_final_results(result: dict[str, Any], documents: list[dict[str, Any]]) -> None:
    st.header("Step 3: Final document-level results")
    st.markdown(
        "Start here. This is the screening answer a user would care about before looking at chunk traces or logs."
    )

    for document_result in result.get("documents", []):
        records = get_records_for_document(result, document_result["document_id"])
        counts = count_labels(records)
        failure_count = document_result["failure_count"]
        explanation = label_explanation(document_result["document_label"], counts, failure_count)

        with st.container(border=True):
            top = st.columns([2.5, 1, 1, 1, 1])
            top[0].subheader(document_result["filename"])
            with top[1]:
                st.caption("Final label")
                label_badge(document_result["document_label"])
            top[2].metric("Chunks", document_result["chunk_count"])
            top[3].metric("Failures", failure_count)
            top[4].metric("Runtime", f"{document_result['total_latency_ms'] / 1000:.2f}s")

            counts_cols = st.columns(3)
            counts_cols[0].metric("Relevant chunks", counts.get("RELEVANT", 0))
            counts_cols[1].metric("Not relevant chunks", counts.get("NOT_RELEVANT", 0))
            counts_cols[2].metric("Uncertain chunks", counts.get("UNCERTAIN", 0) + counts.get("NO_LABEL", 0))

            st.markdown(f"**How this result was decided:** {explanation}")


def show_chunk_decisions(result: dict[str, Any], documents: list[dict[str, Any]]) -> None:
    st.header("Step 4: Chunk-level reasoning")
    st.markdown(
        "This table shows how each chunk was classified by the model. Each row corresponds to one Parasail request. "
        "If the workflow is healthy, output labels should be RELEVANT, NOT_RELEVANT, or UNCERTAIN."
    )

    rows = []
    for record in result.get("records", []):
        rows.append(
            {
                "document": record["filename"],
                "chunk": record["chunk_index"],
                "preview": chunk_preview(documents, record["document_id"], record["chunk_index"]),
                "label": record.get("output_label") or "NO_LABEL",
                "latency_ms": record["latency_ms"],
                "retries": record["retry_count"],
                "success": record["success_boolean"],
                "rationale": extract_rationale(record.get("response_text")),
            }
        )

    if not rows:
        st.info("No chunk decisions were recorded for this run.")
        return

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def show_benchmark_summary(result: dict[str, Any]) -> None:
    st.header("Benchmark summary")
    st.markdown(
        "These metrics summarize Parasail serverless behavior for this run. Use them to judge latency, reliability, and repeatability."
    )
    summary = result["summary"]
    cols = st.columns(4)
    cols[0].metric("Total runtime", f"{summary['total_runtime_seconds']}s")
    cols[1].metric("Average latency", f"{summary['average_latency_ms']} ms")
    cols[2].metric("p50 latency", f"{summary['p50_latency_ms']} ms")
    cols[3].metric("p95 latency", f"{summary['p95_latency_ms']} ms")

    cols = st.columns(4)
    cols[0].metric("Max latency", f"{summary['max_latency_ms']} ms")
    cols[1].metric("Successes", summary["success_count"])
    cols[2].metric("Failures", summary["failure_count"])
    cols[3].metric("Retries", summary["retry_total"])

    for line in interpret_summary(summary):
        st.info(line)


def show_debug_section(result: dict[str, Any]) -> None:
    st.header("Step 5: Debug evidence")
    st.markdown(
        "These are the raw request and response records saved locally for debugging and benchmarking. "
        "Use this section to inspect exact prompts, timestamps, response text, errors, retry behavior, and artifact paths."
    )
    run_id = result["run_id"]
    st.code(
        "\n".join(
            [
                f"Request logs: data/runs/{run_id}_requests.jsonl",
                f"Summary JSON: data/runs/{run_id}_summary.json",
                f"Results JSON: data/runs/{run_id}_results.json",
            ]
        )
    )
    with st.expander("Raw run summary JSON"):
        st.json(result["summary"])
    with st.expander("Raw document results JSON"):
        st.json(result.get("documents", []))
    with st.expander("Raw Parasail request/response records"):
        st.json(result.get("records", []))


def show_screening_result(result: dict[str, Any], documents: list[dict[str, Any]]) -> None:
    st.success(f"Completed run {result['run_id']}")
    show_final_results(result, documents)
    show_chunk_decisions(result, documents)
    show_benchmark_summary(result)
    show_debug_section(result)


def show_repeated_result(result: dict[str, Any]) -> None:
    st.success(f"Completed benchmark {result['run_id']}")
    st.header("Repeated-run consistency")
    st.markdown(
        "This benchmark runs the same documents three times with the same model and prompt. "
        "It helps test whether Parasail-backed screening decisions are stable across repeated runs."
    )
    show_benchmark_summary(result)

    label_rows = [
        {"document_id": document_id, "labels_across_runs": " -> ".join(labels), "changed": len(set(labels)) > 1}
        for document_id, labels in result["labels_by_document"].items()
    ]
    st.subheader("Label stability by document")
    st.dataframe(pd.DataFrame(label_rows), use_container_width=True, hide_index=True)

    with st.expander("Debug: child run summaries"):
        st.json([child["summary"] for child in result["child_results"]], expanded=False)
    with st.expander("Debug: complete repeated-run payload"):
        st.json(result, expanded=False)


def load_saved_summaries() -> list[dict[str, Any]]:
    summaries: list[dict[str, Any]] = []
    for path in sorted(RUNS_DIR.glob("*_summary.json")):
        try:
            with path.open("r", encoding="utf-8") as handle:
                payload = json.load(handle)
            payload["summary_path"] = str(path)
            summaries.append(payload)
        except (json.JSONDecodeError, OSError):
            continue
    return summaries


def show_benchmark_history() -> None:
    st.title("Benchmark History")
    st.caption("Review locally saved Parasail run summaries and compare performance over time.")
    st.markdown(
        "This page reads `data/runs/*_summary.json`. It is the evidence log for your writeup: "
        "runtime, latency, failures, retries, model, and consistency outcomes."
    )

    summaries = load_saved_summaries()
    if not summaries:
        st.info("No saved run summaries found yet. Run a screening benchmark first.")
        return

    df = pd.DataFrame(summaries)
    display_columns = [
        "run_id",
        "run_timestamp",
        "benchmark_name",
        "model",
        "document_count",
        "total_chunk_count",
        "total_runtime_seconds",
        "average_latency_ms",
        "p50_latency_ms",
        "p95_latency_ms",
        "max_latency_ms",
        "failure_rate",
        "retry_total",
        "labels_changed_across_runs",
        "notes",
    ]
    available_columns = [column for column in display_columns if column in df.columns]

    filters = st.columns(2)
    benchmark_options = ["All"] + sorted(df["benchmark_name"].dropna().unique().tolist())
    model_options = ["All"] + sorted(df["model"].dropna().unique().tolist())
    selected_benchmark = filters[0].selectbox("Filter by benchmark", benchmark_options)
    selected_model = filters[1].selectbox("Filter by model", model_options)

    filtered = df.copy()
    if selected_benchmark != "All":
        filtered = filtered[filtered["benchmark_name"] == selected_benchmark]
    if selected_model != "All":
        filtered = filtered[filtered["model"] == selected_model]

    st.subheader("Saved runs")
    st.dataframe(filtered[available_columns], use_container_width=True, hide_index=True)

    chart_df = filtered.copy()
    chart_df["run_label"] = chart_df["run_id"].astype(str).str.slice(0, 28)
    chart_df = chart_df.set_index("run_label")

    st.subheader("Runtime by run")
    st.markdown("Use this to see whether later runs are getting slower or faster for similar workloads.")
    st.bar_chart(chart_df[["total_runtime_seconds"]])

    st.subheader("Latency by run")
    st.markdown("Compare median and tail latency. A large p95 gap can indicate unstable request times.")
    st.line_chart(chart_df[["p50_latency_ms", "p95_latency_ms"]])

    st.subheader("Failure rate by run")
    st.markdown("Failures should generally be zero for small sequential tests. Non-zero runs deserve log inspection.")
    st.bar_chart(chart_df[["failure_rate"]])

    with st.expander("Saved artifact paths"):
        paths = filtered[["run_id", "summary_path"]].copy()
        paths["request_log_path"] = paths["run_id"].apply(lambda run_id: f"data/runs/{run_id}_requests.jsonl")
        paths["results_path"] = paths["run_id"].apply(lambda run_id: f"data/runs/{run_id}_results.json")
        st.dataframe(paths, use_container_width=True, hide_index=True)


def show_workflow() -> None:
    ensure_data_dirs()
    settings = load_settings()

    st.title("Parasail Document Screener")
    st.caption("A local evaluation harness for Parasail serverless in a document-screening workflow.")

    st.header("Step 1: Configure the run")
    st.markdown(
        "Upload documents and define the screening question. The review scope is the instruction Parasail will use "
        "when deciding whether each chunk is relevant."
    )

    uploaded_files = st.file_uploader(
        "Upload PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )
    review_scope = st.text_area(
        "Review scope or screening question",
        placeholder="Example: Identify documents relevant to vendor security risk, privacy obligations, or SOC 2 compliance.",
        height=110,
    )
    show_config_summary(settings)
    st.markdown(
        "Next, the app will extract text, split it into chunks, send each chunk to Parasail with the relevance prompt, "
        "and aggregate the chunk labels into one document-level result."
    )

    if not settings.api_key_configured or not settings.model_configured:
        st.warning("Configure `PARASAIL_API_KEY` and `PARASAIL_MODEL` in `.env` before running inference.")

    documents: list[dict[str, Any]] = []
    if uploaded_files:
        try:
            documents = prepare_documents(uploaded_files, settings)
            show_prepared_documents(documents)
        except Exception as exc:
            st.error(f"Could not parse uploaded document: {exc}")
            return
    else:
        st.info("Upload at least one PDF or TXT file to begin.")

    st.header("Step 2: Run the screening")
    st.markdown(
        "Run one pass for a quick product evaluation, or run the repeated benchmark to test consistency. "
        "The first run should usually be a single pass on one small document."
    )
    can_run = bool(documents) and bool(review_scope.strip()) and settings.api_key_configured and settings.model_configured
    if documents and not review_scope.strip():
        st.warning("Enter a review scope before running. The model needs a clear screening question.")

    left, middle, right = st.columns(3)
    single = left.button("Run screening", type="primary", disabled=not can_run)
    repeated = middle.button("Run repeated benchmark x3", disabled=not can_run)
    long_doc = right.button("Run long-document stress", disabled=not can_run)

    if single:
        status = st.status("Screening documents with Parasail serverless...", expanded=True)
        status.write("Extracted text and chunks are ready.")
        status.write("Sending chunk-level relevance prompts sequentially.")
        result = run_screening(
            documents=documents,
            settings=settings,
            review_scope=review_scope,
            benchmark_name="single_document_latency" if len(documents) == 1 else "small_corpus_throughput",
            notes="Sequential serverless run from Streamlit UI",
        )
        status.update(label="Screening complete", state="complete", expanded=False)
        show_screening_result(result, documents)

    if repeated:
        status = st.status("Running three sequential benchmark passes...", expanded=True)
        status.write("Each pass uses the same documents, model, prompt, and review scope.")
        result = run_repeated_benchmark(
            documents=documents,
            settings=settings,
            review_scope=review_scope,
            repeats=3,
        )
        status.update(label="Repeated benchmark complete", state="complete", expanded=False)
        show_repeated_result(result)

    if long_doc:
        status = st.status("Running long-document stress test...", expanded=True)
        status.write("This is most useful when the uploaded document produces many chunks.")
        result = run_screening(
            documents=documents,
            settings=settings,
            review_scope=review_scope,
            benchmark_name="long_document_stress",
            notes="Use with a document producing 20 or more chunks.",
        )
        status.update(label="Stress run complete", state="complete", expanded=False)
        show_screening_result(result, documents)


def main() -> None:
    ensure_data_dirs()
    page = st.sidebar.radio("View", ["Screening Workflow", "Benchmark History"])
    if page == "Benchmark History":
        show_benchmark_history()
    else:
        show_workflow()


if __name__ == "__main__":
    main()

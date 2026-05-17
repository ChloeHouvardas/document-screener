from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import pandas as pd
import streamlit as st

from screener.benchmark import run_repeated_benchmark, run_screening
from screener.chunking import chunk_text
from screener.config import load_settings
from screener.parsing import extract_text
from screener.storage import ensure_data_dirs, save_upload, safe_filename, write_json


st.set_page_config(page_title="Parasail Document Screener", layout="wide")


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
        }
        write_json(
            Path("data") / "runs" / f"{document_id}_extracted.json",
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


def show_config(settings: Any) -> None:
    with st.sidebar:
        st.header("Parasail Config")
        st.write("Base URL:", settings.parasail_base_url)
        st.write("Model:", settings.parasail_model or "not set")
        st.write("API key:", settings.redacted_api_key())
        st.write("Chunk size:", settings.max_chars_per_chunk)
        st.write("Overlap:", settings.chunk_overlap_chars)
        st.write("Max retries:", settings.max_retries)
        if not settings.api_key_configured:
            st.error("Set PARASAIL_API_KEY before running inference.")
        if not settings.model_configured:
            st.error("Set PARASAIL_MODEL before running inference.")


def show_result(result: dict[str, Any]) -> None:
    st.subheader("Run Summary")
    st.json(result["summary"], expanded=False)

    st.subheader("Document Results")
    if result.get("documents"):
        st.dataframe(pd.DataFrame(result["documents"]), use_container_width=True)

    st.subheader("Chunk Request Logs")
    records = result.get("records", [])
    if records:
        table = pd.DataFrame(
            [
                {
                    "filename": record["filename"],
                    "chunk_index": record["chunk_index"],
                    "label": record.get("output_label"),
                    "success": record["success_boolean"],
                    "latency_ms": record["latency_ms"],
                    "retry_count": record["retry_count"],
                    "error_type": record.get("error_type"),
                }
                for record in records
            ]
        )
        st.dataframe(table, use_container_width=True)
        with st.expander("Raw per-request records"):
            st.json(records)


def show_repeated_result(result: dict[str, Any]) -> None:
    st.subheader("Repeated Benchmark Summary")
    st.json(result["summary"], expanded=False)

    label_rows = [
        {"document_id": document_id, "labels": labels, "changed": len(set(labels)) > 1}
        for document_id, labels in result["labels_by_document"].items()
    ]
    st.subheader("Label Stability")
    st.dataframe(pd.DataFrame(label_rows), use_container_width=True)

    with st.expander("Child run summaries"):
        st.json([child["summary"] for child in result["child_results"]], expanded=False)


def main() -> None:
    ensure_data_dirs()
    settings = load_settings()

    st.title("Parasail Document Screener")
    st.caption("Local serverless evaluation harness: upload, chunk, screen, log, benchmark.")
    show_config(settings)

    review_scope = st.text_area(
        "Review scope",
        value="Identify whether this document contains information relevant to the user's review or evaluation task.",
        height=90,
    )

    uploaded_files = st.file_uploader(
        "Upload PDF or TXT files",
        type=["pdf", "txt"],
        accept_multiple_files=True,
    )

    if not uploaded_files:
        st.info("Upload at least one PDF or TXT file to begin.")
        return

    try:
        documents = prepare_documents(uploaded_files, settings)
    except Exception as exc:
        st.error(f"Could not parse uploaded document: {exc}")
        return

    st.subheader("Prepared Documents")
    st.dataframe(
        pd.DataFrame(
            [
                {
                    "filename": document["filename"],
                    "char_count": document["char_count"],
                    "chunk_count": document["chunk_count"],
                }
                for document in documents
            ]
        ),
        use_container_width=True,
    )

    with st.expander("Extracted text preview"):
        for document in documents:
            st.markdown(f"**{document['filename']}**")
            st.text(document["text"][:2500] or "[no extracted text]")

    if not settings.api_key_configured or not settings.model_configured:
        st.warning("Configure PARASAIL_API_KEY and PARASAIL_MODEL to run Parasail requests.")
        return

    left, middle, right = st.columns(3)
    with left:
        single = st.button("Run single pass", type="primary")
    with middle:
        repeated = st.button("Run repeated benchmark x3")
    with right:
        long_doc = st.button("Run long-document stress")

    if single:
        with st.spinner("Screening documents sequentially with Parasail serverless..."):
            result = run_screening(
                documents=documents,
                settings=settings,
                review_scope=review_scope,
                benchmark_name="single_document_latency" if len(documents) == 1 else "small_corpus_throughput",
                notes="Sequential serverless run from Streamlit UI",
            )
        st.success(f"Completed run {result['run_id']}")
        show_result(result)

    if repeated:
        with st.spinner("Running three sequential benchmark passes..."):
            result = run_repeated_benchmark(
                documents=documents,
                settings=settings,
                review_scope=review_scope,
                repeats=3,
            )
        st.success(f"Completed benchmark {result['run_id']}")
        show_repeated_result(result)

    if long_doc:
        with st.spinner("Running long-document stress test sequentially..."):
            result = run_screening(
                documents=documents,
                settings=settings,
                review_scope=review_scope,
                benchmark_name="long_document_stress",
                notes="Use with a document producing 20 or more chunks.",
            )
        st.success(f"Completed stress run {result['run_id']}")
        show_result(result)


if __name__ == "__main__":
    main()

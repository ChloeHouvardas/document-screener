# Parasail Document Screener MVP Plan

## Goal

Build the smallest local evaluation harness that can upload PDF/TXT files, extract and chunk text, send chunk-level relevance prompts to Parasail serverless, store raw outputs and timing metadata, show simple document-level results, and produce numerical benchmark data.

## Core MVP Checklist

- [x] Create a local Streamlit app runnable with `streamlit run app.py`.
- [x] Load Parasail configuration from `.env`.
- [x] Support `PARASAIL_API_KEY`.
- [x] Support `PARASAIL_BASE_URL`, defaulting to `https://api.parasail.io/v1`.
- [x] Support `PARASAIL_MODEL`.
- [x] Redact the API key in the UI.
- [x] Upload one or more PDF/TXT files.
- [x] Save uploaded files under `data/uploads/`.
- [x] Extract plain text from TXT files.
- [x] Extract plain text from PDF files with PyMuPDF.
- [x] Show extracted text preview.
- [x] Chunk extracted text deterministically.
- [x] Configure chunk size with `MAX_CHARS_PER_CHUNK`.
- [x] Configure overlap with `CHUNK_OVERLAP_CHARS`.
- [x] Store chunk metadata: index, character offsets, text, and character count.
- [x] Implement one built-in relevance-screening prompt.
- [x] Allow the user to provide a review scope.
- [x] Call Parasail serverless through OpenAI-compatible chat completions.
- [x] Process chunk requests synchronously/sequentially.
- [x] Support a small retry count with `MAX_RETRIES`.
- [x] Parse model output into `RELEVANT`, `NOT_RELEVANT`, or `UNCERTAIN`.
- [x] Aggregate chunk labels into one document-level relevance result.
- [x] Show a document results table.
- [x] Show per-chunk request logs in the UI.
- [x] Save extracted/chunk metadata under `data/runs/`.
- [x] Save one JSONL record per Parasail request.
- [x] Save one summary JSON per run.
- [x] Save one results JSON per run.

## Required Logging Checklist

For every Parasail request:

- [x] `run_id`
- [x] `document_id`
- [x] `filename`
- [x] `chunk_index`
- [x] `prompt_name`
- [x] `model`
- [x] `start_timestamp`
- [x] `end_timestamp`
- [x] `latency_ms`
- [x] `success_boolean`
- [x] `error_type`
- [x] `error_message`
- [x] `retry_count`
- [x] `response_text`
- [x] `raw_response_path`
- [x] `chunk_char_count`
- [x] `output_label`

For every benchmark/run summary:

- [x] `benchmark_name`
- [x] `run_timestamp`
- [x] `model`
- [x] `document_count`
- [x] `total_chunk_count`
- [x] `total_runtime_seconds`
- [x] `request_count`
- [x] `success_count`
- [x] `failure_count`
- [x] `failure_rate`
- [x] `average_latency_ms`
- [x] `p50_latency_ms`
- [x] `p95_latency_ms`
- [x] `max_latency_ms`
- [x] `retry_total`
- [x] `labels_changed_across_runs`
- [x] `notes`

## Benchmark Checklist

- [x] Single-pass benchmark for one document or a small corpus.
- [x] Repeated-run consistency benchmark with 3 sequential runs.
- [x] Long-document stress benchmark button.
- [x] Capture latency statistics.
- [x] Capture success/failure counts.
- [x] Capture retry totals.
- [x] Capture whether labels changed across repeated runs.
- [ ] Manual setup-friction note workflow.
- [ ] Requests-per-minute metric in summary.

## Minimal Project Structure Checklist

- [x] `app.py`
- [x] `requirements.txt`
- [x] `.env.example`
- [x] `README.md`
- [x] `screener/config.py`
- [x] `screener/parsing.py`
- [x] `screener/chunking.py`
- [x] `screener/parasail.py`
- [x] `screener/storage.py`
- [x] `screener/benchmark.py`
- [x] `data/uploads/`
- [x] `data/runs/`
- [x] Minimal chunking tests.

## Verification Checklist

- [x] `python -m compileall app.py screener tests` passes.
- [x] `pytest -q` passes.
- [x] Parasail `/v1/models` works with the configured API key.
- [x] Live Parasail smoke request works after billing setup.
- [x] Local Streamlit server starts.
- [ ] End-to-end uploaded-document run verified with a real user document.

## Nice-To-Have Only If Time Remains

- [ ] Structured extraction prompt.
- [ ] `/models` lookup button in the UI.
- [ ] Tiny concurrency option, capped and off by default.
- [ ] Batch JSONL export only, without submission.
- [ ] Download benchmark CSV.
- [ ] Better PDF page metadata.
- [ ] More polished tables.
- [ ] Retry failed chunks button.
- [ ] Add `requests_per_minute` or `chunks_per_minute` to benchmark summaries.
- [ ] Add setup-friction notes field to the UI.

## Explicitly Deferred

- [ ] Parasail batch submission.
- [ ] Parasail dedicated mode.
- [ ] Database storage.
- [ ] Background workers.
- [ ] React/FastAPI split.
- [ ] Prompt editor.
- [ ] Multi-model comparison UI.
- [ ] Rich dashboard.
- [ ] Authentication.
- [ ] Deployment setup.

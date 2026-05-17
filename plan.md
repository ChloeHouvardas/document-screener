# Parasail Document Screener Evaluation Plan

## Objective

Evolve the current Streamlit MVP into a lightweight Parasail evaluation harness that covers the major Parasail product areas through small, testable workflows. The app should remain local, file-backed, and focused on hands-on evidence collection rather than becoming a production platform.

## Current Architecture

```text
Streamlit UI (app.py)
  - Screening Workflow
  - Benchmark History
  - Model discovery / comparison controls
  - Feature Test Cases

Local services (screener/)
  - config.py: env-based Parasail and chunking settings
  - parsing.py: PDF/TXT text extraction
  - chunking.py: deterministic chunk generation
  - parasail.py: OpenAI-compatible Parasail client
  - benchmark.py: screening, repeated-run, and model-comparison orchestration
  - storage.py: local JSON/JSONL artifact helpers
  - test_cases.py: structured Parasail feature quality test catalog

Local artifacts (data/)
  - uploads/: original uploaded files
  - runs/: extracted chunk metadata, request logs, summaries, results, model catalog snapshots

External dependency
  - Parasail serverless API at https://api.parasail.io/v1
```

## Product Coverage Strategy

| Parasail feature | Coverage status | Smallest meaningful workflow | Phase |
|---|---:|---|---:|
| Serverless endpoints | Directly covered | Chunk-level relevance screening via chat completions | Phase 1 |
| OpenAI-compatible API | Directly covered | Store rendered OpenAI-style request bodies and raw responses | Phase 1 |
| Broad model support | In progress | `/models` lookup, catalog snapshots, model selection, model comparison | Phase 2 |
| Rate-limit tiers / usage controls | Partially covered | Sequential and later low-concurrency runs with rate-limit/error tracking | Phase 2 |
| Cost-focused deployment | Partially covered | Throughput/latency metrics now; pricing estimates later | Phase 2/4 |
| Batch processing | Not yet covered | Export/submit JSONL batch jobs and ingest results | Phase 3 |
| Dedicated endpoints | Not yet covered | Optional dedicated config path running same workflow | Phase 3 |
| Custom/private models | Not yet covered | Free-form model ID first; direct test only with account access | Phase 4 |
| Prompt caching discounts | Not yet covered | Batch repeated-prefix experiment if cached token data is visible | Phase 4 |
| Autoscaling / hardware matching | Indirect only | Documented assessment plus dedicated benchmark observations | Phase 4 |
| Zero-day model availability | In progress | Timestamped model catalog snapshots | Phase 2 |
| No long-term contracts / self-service | Indirect only | Setup-friction notes and writeup evidence | Phase 1/4 |

## Feature Quality Test Coverage

Goal: Maintain a concrete test-case catalog that maps Parasail product claims to direct tests, app-assisted tests, future tests, conditional tests, and manual assessments.

- [x] Add structured feature test case catalog in `screener/test_cases.py`.
- [x] Cover all requested Parasail feature areas in the test catalog.
- [x] Add `Feature Test Cases` page to the Streamlit app.
- [x] Show coverage summary by feature and status.
- [x] Show filterable test case matrix.
- [x] Show detailed procedures with workload, steps, evidence, metrics, good signals, and bad signals.
- [x] Add `TEST_CASES.md` with the test suite overview and execution order.
- [x] Add `TEST_RESULTS.md` summarizing the latest automated test run.
- [x] Add automated tests validating test case IDs, coverage areas, evidence requirements, and quality signals.
- [x] Run automated tests: `pytest -q` passes with 5 tests.
- [x] Run compile check: `python -m compileall app.py screener tests` passes.
- [ ] Run live TC-01 through TC-07 workflows and attach resulting artifact paths to `TEST_RESULTS.md`.
- [ ] Add manual notes for TC-16, TC-18, and TC-19.
- [ ] Add result status fields per test case if the app needs interactive tracking later.

## Phase 1: Stabilize Serverless MVP

Goal: Make the existing serverless document-screening flow reliable, interpretable, and evidence-producing.

- [x] Local Streamlit app runnable with `streamlit run app.py`.
- [x] PDF/TXT upload.
- [x] Local text extraction.
- [x] Deterministic chunking.
- [x] Review scope input.
- [x] Parasail serverless chat-completions calls.
- [x] Relevance label parsing: `RELEVANT`, `NOT_RELEVANT`, `UNCERTAIN`.
- [x] Document-level aggregation.
- [x] Sequential screening run.
- [x] Repeated-run consistency benchmark.
- [x] Long-document stress run.
- [x] Benchmark History view.
- [x] Raw request/response debug visibility.
- [x] Local JSONL request logs.
- [x] Local summary/result JSON artifacts.
- [x] Human-readable result-first UI.
- [x] Store rendered OpenAI-style request body in logs.
- [x] Capture latency, failures, retries, and labels.
- [x] Capture `requests_per_minute` and `chunks_per_minute` in new run summaries.
- [ ] Add setup-friction notes field to saved run summaries.
- [ ] Verify end-to-end uploaded-document run with a real user document.

## Phase 2: Model Coverage And Controlled Comparisons

Goal: Test Parasail's model catalog and compare serverless models without changing the core workflow.

- [x] Add Parasail `/models` lookup through the existing API key/base URL.
- [x] Save timestamped model catalog snapshots under `data/runs/`.
- [x] Show available models in the UI.
- [x] Allow model selection per screening run.
- [x] Allow free-form model override for models not in the catalog.
- [x] Add model comparison workflow for 2-3 selected serverless models.
- [x] Save each model comparison child run as normal run evidence.
- [x] Show comparison table with labels, latency, failures, retries, and run IDs.
- [ ] Add explicit rate-limit error classification.
- [ ] Add conservative low-concurrency benchmark option.
- [ ] Add optional manual pricing table for rough cost estimates.
- [ ] Add model catalog history chart/table beyond latest snapshot.

## Phase 3: Batch And Dedicated Evaluation Paths

Goal: Cover the next major Parasail modes without rewriting the app into a platform.

- [ ] Add batch JSONL export from existing rendered chunk prompts.
- [ ] Use stable `custom_id` values mapping run/document/chunk/task/model.
- [ ] Store generated batch input files under `data/runs/`.
- [ ] Add batch submission only after export is verified.
- [ ] Poll batch status and save provider metadata.
- [ ] Ingest batch output JSONL.
- [ ] Normalize batch results into the same document/chunk result shape as serverless.
- [ ] Add serverless-vs-batch comparison view.
- [ ] Add dedicated endpoint config fields.
- [ ] Allow running the existing screening workflow against a dedicated endpoint/model.
- [ ] Add serverless-vs-dedicated comparison view.
- [ ] Keep dedicated deployment/provisioning management out of scope.

## Phase 4: Advanced Coverage And Reporting

Goal: Turn saved evidence into a product-evaluation report and cover account-dependent features honestly.

- [ ] Add evaluation report page.
- [x] Include feature coverage matrix: directly tested, indirectly assessed, not tested.
- [ ] Add markdown or JSON report export.
- [ ] Add setup-friction and self-service notes to the report.
- [ ] Add pricing/cost comparison summary if reliable pricing inputs are available.
- [ ] Add private/custom model test workflow only if account access exists.
- [ ] Document private/custom model test procedure if direct access is unavailable.
- [ ] Add prompt caching experiment only if batch usage exposes cached-token metrics.
- [ ] Document autoscaling/hardware matching assessment instead of pretending to directly test internals.
- [ ] Document zero-day/fast model availability using model catalog snapshots and docs notes.

## Directly Testable Vs Indirectly Assessable

### Directly testable in this app

- [x] Serverless endpoint inference.
- [x] OpenAI-compatible chat-completions request flow.
- [x] Chunk-level document inference.
- [x] Repeated-run consistency.
- [x] Broad serverless model availability through `/models`.
- [x] Model-to-model comparison on the same documents.
- [x] Feature quality test-case catalog and UI checklist.
- [ ] Batch processing.
- [ ] Dedicated endpoint inference.
- [ ] Rate-limit behavior under controlled low concurrency.

### Indirectly assessable or account-dependent

- [ ] Custom/private models, unless a private model is available to this account.
- [ ] Prompt caching discounts, unless cached-token usage or billing evidence is visible.
- [ ] Autoscaling and hardware matching, because Parasail internals are not directly observable from this app.
- [ ] No long-term contracts/self-service, assessed through setup experience and billing/docs notes.
- [ ] Zero-day model availability, assessed through catalog snapshots over time.

## Architecture Rules

- Keep Streamlit as the only UI/runtime surface.
- Keep local JSON/JSONL file storage; do not add a database yet.
- Keep all Parasail-specific API work inside `screener/parasail.py`.
- Keep orchestration and benchmark logic inside `screener/benchmark.py`.
- Preserve raw request/response logs for every external API call.
- Add new Parasail modes by normalizing back into the existing result shape.
- Prefer small evaluation workflows over production abstractions.
- Do not add auth, deployment, background workers, or a React/FastAPI split unless the project scope changes.

## Recommended Next Step

Run the live available test cases TC-01 through TC-07 against a small document set, then update `TEST_RESULTS.md` with the resulting run IDs and artifact paths. This turns the new catalog from a checklist into concrete Parasail evaluation evidence.

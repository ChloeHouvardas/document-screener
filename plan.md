# Parasail Document Screener: Current Implementation Status And Evaluation Coverage

## 1. Current Project Status

The project is a local Streamlit evaluation harness for testing Parasail in a document-screening workflow. It can upload PDF/TXT files, extract and chunk text, send chunk-level relevance prompts to Parasail serverless through an OpenAI-compatible chat-completions flow, aggregate chunk labels into document-level results, compare serverless models, and save local evidence as JSON/JSONL artifacts.

Working app views:

- Screening Workflow
- Benchmark History
- Feature Test Cases

Current evidence collected:

- Automated local tests pass: `pytest -q` reports 5 tests passing.
- Compile check passes: `python -m compileall app.py screener tests`.
- Live Parasail `/models` lookup has been verified.
- A small live Parasail serverless smoke request has been verified.
- Local run artifacts are saved under `data/runs/`.

Still incomplete:

- Batch mode is not implemented.
- Dedicated endpoint mode is not implemented.
- Private/custom model workflows are not implemented.
- Prompt caching discounts are not tested.
- Cost tracking is limited to runtime/request metrics, not pricing estimates.

## 2. Completed Work Checklist

Implemented and verified:

- [x] Local Streamlit app runnable with `streamlit run app.py`.
- [x] PDF/TXT upload.
- [x] Local file storage under `data/uploads/`.
- [x] PDF text extraction with PyMuPDF.
- [x] TXT text extraction.
- [x] Deterministic text chunking.
- [x] Review scope input.
- [x] Parasail serverless chat-completions requests.
- [x] OpenAI-compatible request body logging.
- [x] Relevance prompt: `relevance_v1`.
- [x] Chunk labels: `RELEVANT`, `NOT_RELEVANT`, `UNCERTAIN`.
- [x] Document-level label aggregation.
- [x] Human-readable final document result view.
- [x] Chunk-level decision table.
- [x] Debug section with raw request/response records.
- [x] JSONL request logs under `data/runs/`.
- [x] Run summary JSON files.
- [x] Run result JSON files.
- [x] Single screening run workflow.
- [x] Repeated x3 benchmark workflow.
- [x] Long-document stress workflow.
- [x] Benchmark History page.
- [x] Runtime, latency, success/failure, retry, and label metrics.
- [x] `requests_per_minute` and `chunks_per_minute` in new run summaries.
- [x] Parasail `/models` lookup.
- [x] Timestamped model catalog snapshots.
- [x] Model selection per run.
- [x] Free-form model override.
- [x] 2-3 model comparison workflow.
- [x] Model comparison result table.
- [x] Feature coverage checklist/catalog.
- [x] Feature Test Cases app page.
- [x] `TEST_CASES.md`.
- [x] `TEST_RESULTS.md`.
- [x] `bugs.md`.
- [x] Automated tests for chunking and feature coverage catalog.
- [x] Automated tests pass: `pytest -q`.
- [x] Compile check passes.

## 3. Partially Complete Work

- [ ] Rate-limit behavior is only partially observable through generic errors/retries; 429s are not classified separately yet.
- [ ] Cost-focused evaluation has runtime/request/throughput metrics but no pricing or token-cost estimator.
- [ ] Broad model support has model discovery and comparison, but coverage depends on running more models over real documents.
- [ ] Zero-day/fast model availability can be observed through catalog snapshots, but requires snapshots over time.
- [ ] Self-service/setup-friction assessment is manual and not stored as structured app data.

## 4. Not Yet Implemented

- [ ] Batch processing: JSONL export, submission, polling, ingestion, and serverless-vs-batch comparison.
- [ ] Dedicated endpoints: dedicated config path, live dedicated run, and serverless-vs-dedicated comparison.
- [ ] Custom/private models: secure private model configuration and account-dependent validation.
- [ ] Prompt caching discounts: batch workload and billing/usage evidence for cached-token savings.
- [ ] Cost estimation: pricing inputs, token/cost summaries, and cost-per-document comparisons.
- [ ] Rate-limit testing: explicit rate-limit classification and conservative low-concurrency benchmark.

## 5. Parasail Feature Coverage Table

| Parasail feature | Current status | How it is covered | What is still missing | Priority |
|---|---|---|---|---|
| Serverless endpoints | Directly covered | Chunk-level screening via serverless chat completions | More real-document benchmark runs | High |
| OpenAI-compatible API | Directly covered | OpenAI SDK with Parasail base URL; request bodies logged | None for MVP | High |
| Broad model support | Directly covered, but not exhaustive | `/models` lookup, model selector, model comparison workflow | More model comparisons over real docs | High |
| Rate-limit tiers / usage controls | Partially covered | Failures/retries are logged | 429 classification and controlled low-concurrency test | Medium |
| Cost-focused deployment | Partially covered | Runtime, request count, throughput, retries, failures | Pricing/token estimator | Medium |
| Zero-day / fast model availability | Indirect/app-assisted | Timestamped model catalog snapshots | Multiple snapshots over time | Medium |
| No long-term contracts / self-service access | Indirect only | Manual billing/setup experience | Structured setup notes | Medium |
| Batch processing | Not covered | Not implemented | Batch workflow | High |
| Dedicated instances/endpoints | Not covered | Not implemented | Dedicated workflow and endpoint access | Medium |
| Custom/private models | Not covered/account-dependent | Free-form model override only | Private model access and secure config | Low/conditional |
| Prompt caching discounts | Not covered | Not implemented | Batch caching workload and billing evidence | Low/conditional |
| Autoscaling / hardware matching | Indirect only | External latency/throughput observations only | No direct visibility into Parasail internals | Low/manual |
| Rapid prototyping to production | Partially assessed | Serverless workflow plus model comparison | Batch/dedicated path | Medium |

## 6. Next Steps

Priority order:

1. Run a real document set through the current serverless workflow and save the resulting artifact paths.
2. Run a 2-3 model comparison on the same document set.
3. Add structured setup-friction notes for billing, API key setup, model selection, and first successful inference.
4. Add explicit rate-limit error classification.
5. Add a conservative low-concurrency benchmark.
6. Add a simple pricing/token-cost estimator.
7. Add batch JSONL export.
8. Add batch submission and ingestion only after JSONL export is traceable.
9. Add dedicated endpoint support only if a real dedicated endpoint is available.

## 7. Coverage Honesty

Directly covered:

- Serverless endpoint inference.
- OpenAI-compatible chat-completions request flow.
- PDF/TXT document ingestion.
- Local parsing and chunking.
- Chunk-level relevance inference.
- Document-level aggregation.
- Local request/response evidence collection.
- Benchmark summaries and history.
- `/models` lookup.
- Serverless model selection.
- Serverless model comparison.

Partially covered:

- Broad model support.
- Rate-limit/usage controls.
- Cost-focused deployment.
- Rapid prototyping to production.
- Zero-day/fast model availability.

Indirect only:

- No long-term contracts/self-service access.
- Autoscaling/hardware matching.
- Setup friction and procurement experience.

Not covered yet:

- Batch processing.
- Dedicated endpoints.
- Custom/private models.
- Prompt caching discounts.
- Serverless-vs-batch comparison.
- Serverless-vs-dedicated comparison.

Do not claim the uncovered features have been tested until the app produces live run artifacts or documented manual evidence for them.

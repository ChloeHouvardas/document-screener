# Parasail Technical Evaluation Results

Results from the downloaded `testpapers/` corpus. Valid live runs used `parasail-gpt-oss-20b` unless otherwise noted to keep evaluation cost bounded.

Combined run summary:

```text
data/runs/technical_eval_testpaper_run_summary.json
```

## Test Corpus

| File | Domain | Use in evaluation |
|---|---|---|
| `cs_attention_is_all_you_need.pdf` | Computer science / AI | Short document, model comparison, invalid model test |
| `medicine_clinical_evidence_synthesis_llms.pdf` | Medicine / clinical evidence | Repeated-run consistency, small corpus |
| `physics_gravitational_wave_inference.pdf` | Physics / gravitational waves | Long-document stress, small corpus |
| `climate_change_bibliometrics.pdf` | Climate / bibliometrics | Medium document, small corpus |
| `economics_labor_market_new_technologies.pdf` | Economics / labor markets | Small corpus |

## Performance Results

| Test | Condition | Metrics | Result | Notes |
|---|---|---|---|---|
| PERF-01 | Short document | 2 chunks; 70.39s runtime; avg 35,176 ms; p50 1,276 ms; p95/max 69,076 ms; 0 failures | Pass with tail-latency concern | Run ID: `PERF-01_short_document_2026-05-17T022455.076525Z0000_177113f1`. One request was a large outlier. |
| PERF-02 | Medium document | 6 chunks; 10.74s runtime; avg 1,785.5 ms; p50 1,549 ms; p95/max 2,312 ms; 0 failures | Pass | Run ID: `PERF-02_medium_document_2026-05-17T022605.462753Z0000_66f1a1ea`. Stable latency. |
| PERF-03 | Long document | 20 chunks; 36.18s runtime; avg 1,806.95 ms; p50 1,605 ms; p95 2,272 ms; max 4,584 ms; 0 failures | Pass | Run ID: `PERF-03_long_document_2026-05-17T022616.204864Z0000_9e8abb3e`. Full physics paper completed cleanly. |
| PERF-04 | Different models | `parasail-gpt-oss-20b`: 3.07s, avg 1,525 ms, label `not_relevant`; `parasail-llama-33-70b-fp8`: 2.72s, avg 1,350 ms, label `relevant`; both 0 failures | Pass; output differed by model | Run ID: `model_comparison_2026-05-17T022953.570167Z0000_38d6718c`. Useful example of model-dependent judgment. |
| PERF-05 | OpenAI-compatible request | Request logs include `request_body` with model/messages/temperature; valid runs succeeded | Pass | Evidence available in request JSONL files listed below. |

## Scalability Results

| Test | Condition | Metrics | Result | Notes |
|---|---|---|---|---|
| SCALE-01 | One document vs small corpus | Medium doc: 6 chunks, 10.74s, 33.52 req/min, 0 failures. Small corpus: 10 chunks, 92.14s, 6.51 req/min, 0 failures | Partial pass | Corpus run had a major latency outlier, so throughput was much lower despite no failures. |
| SCALE-02 | Low workload volume | Short doc: 2 chunks, 0 failures. Medium doc: 6 chunks, 0 failures | Pass | Low-volume sequential workloads completed cleanly. |
| SCALE-03 | Moderate workload volume | 5 docs; 10 chunks; 92.14s runtime; avg 9,210.2 ms; p50 1,528 ms; p95/max 76,931 ms; 0 failures | Pass with tail-latency concern | Run ID: `SCALE-03_small_corpus_2026-05-17T022652.386816Z0000_f3052877`. One slow request dominated runtime. |
| SCALE-04 | Controlled concurrency | 429s, retries, failure rate | Future | Requires low-concurrency benchmark support. |
| SCALE-05 | Batch workload | batch runtime, output mapping, failures | Future | Requires batch support. |

## Reliability Results

| Test | Condition | Metrics | Result | Notes |
|---|---|---|---|---|
| REL-01 | Repeated identical runs | 3 repeats; 6 total requests; labels changed: false; 89.04s runtime; 0 failures | Pass with tail-latency concern | Run ID: `repeated_run_consistency_2026-05-17T022824.532239Z0000_44bdad57`. Labels were stable, but one request took 80,024 ms. |
| REL-02 | Invalid model ID | 1 request; 0 successes; 1 failure; failure rate 1.0; error logged | Pass | Run ID: `REL-02_invalid_model_2026-05-17T022959.370349Z0000_ae0dce2a`. Failure path was captured without crashing the run. |
| REL-03 | Invalid API/base URL config | Error type: `APIConnectionError`; message: `Connection error.` | Pass | Error is clear enough for developer debugging, but not very explanatory for nontechnical users. |
| REL-04 | Retry behavior | Valid runs had `retry_total=0`; invalid model used max retries 0 | Not exercised for transient retries | No transient provider failure occurred during this run. |
| REL-05 | Partial failure workflow | Invalid model run produced a clean failed-request artifact | Partial pass | A mixed success/failure chunk run was not produced; only all-failed invalid model case was exercised. |
| REL-06 | Model catalog availability | 79 models returned; snapshot saved | Pass | Snapshot: `data/runs/model_catalog_REL-06_2026-05-17T022959.950050Z0000.json`. |

## Documentation / Ops Results

| Test | Condition | Metrics or observations | Result | Notes |
|---|---|---|---|---|
| OPS-01 | Fresh setup friction | Prior setup required API key and billing before inference | Partial | Billing was the main setup blocker earlier. |
| OPS-02 | Billing clarity | Usage-based billing required explanation | Partial | Billing became clear after checking docs/UI, but was not obvious initially. |
| OPS-03 | Model selection clarity | `/models` returned 79 models | Pass | Catalog is broad; choosing the best model still requires judgment. |
| OPS-04 | Provider swap clarity | App uses Parasail base URL with OpenAI-compatible request body | Pass | No workflow rewrite needed for serverless call path. |
| OPS-05 | Evidence collection clarity | Request logs, summaries, results, and catalog snapshot saved under `data/runs/` | Pass | Artifacts are easy to locate once run ID is known. |
| OPS-06 | Production path clarity | Batch/dedicated still not implemented | Partial | Next steps are clear in `plan.md`, but not yet exercised. |

## Key Artifact Paths

| Test | Artifact |
|---|---|
| PERF-01 | `data/runs/PERF-01_short_document_2026-05-17T022455.076525Z0000_177113f1_requests.jsonl` |
| PERF-02 | `data/runs/PERF-02_medium_document_2026-05-17T022605.462753Z0000_66f1a1ea_requests.jsonl` |
| PERF-03 | `data/runs/PERF-03_long_document_2026-05-17T022616.204864Z0000_9e8abb3e_requests.jsonl` |
| SCALE-03 | `data/runs/SCALE-03_small_corpus_2026-05-17T022652.386816Z0000_f3052877_requests.jsonl` |
| REL-02 | `data/runs/REL-02_invalid_model_2026-05-17T022959.370349Z0000_ae0dce2a_requests.jsonl` |
| REL-06 | `data/runs/model_catalog_REL-06_2026-05-17T022959.950050Z0000.json` |

## Main Takeaways

- Valid serverless document-screening runs completed with zero failures.
- Medium and long document runs had stable request latency around 1.5-2.3 seconds p50/p95.
- A few severe tail-latency outliers appeared in short/corpus/repeated tests, materially affecting total runtime.
- Repeated identical runs produced stable document labels.
- Different serverless models produced different document-level labels on the same excerpt, which is important for model-selection evaluation.
- Invalid model configuration failed cleanly and produced inspectable evidence.
- Batch, dedicated, prompt caching, private models, and controlled concurrency remain untested.

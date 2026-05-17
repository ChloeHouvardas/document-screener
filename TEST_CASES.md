# Parasail Technical Evaluation Test Cases

This document reframes the Parasail Document Screener tests around the technical evaluation section of the report: performance, scalability, reliability, and documentation / operational clarity.

The goal is to make “various conditions” explicit for this project:

- short vs medium vs long documents
- one document vs small corpus
- low vs moderate workload volume
- repeated identical runs
- different serverless models
- valid vs invalid configuration
- low rate-limit pressure / controlled concurrency
- successful vs partial-failure workflows
- setup and provider-swap friction

## Coverage Levels

- **Direct:** The current Streamlit app can run the workflow and save evidence.
- **App-assisted:** The app collects useful evidence, but final judgment needs manual notes.
- **Manual:** Requires evaluator observation outside the app.
- **Future:** Requires features not implemented yet.

# Technical Evaluation Test Matrix

## Performance

| ID | Category | Condition being tested | Scenario / workload | What to measure | Expected good signal | Expected bad signal | Evidence/artifacts | Status |
|---|---|---|---|---|---|---|---|---|
| PERF-01 | Performance | Short document size | One short TXT file, 1-2 chunks | runtime, latency, success count, label | Fast completion, zero failures, clear label | Slow tiny-input response, unclear label, failure | request JSONL, summary JSON, result JSON | Direct |
| PERF-02 | Performance | Medium document size | One PDF/TXT, 3-10 chunks | runtime, avg latency, p50, p95, max, failures | Stable p50/p95, no failures, useful result | High tail latency, failed chunks, hard-to-trust result | run summary, chunk table, raw logs | Direct |
| PERF-03 | Performance | Long document size | One long document, 20+ chunks | runtime, slowest chunk, failures, retries | Completes without manual recovery | Timeouts, many failures, unclear aggregation | stress summary, request JSONL | Direct |
| PERF-04 | Performance | Different serverless models | Same docs/scope across selected models | latency by model, labels, failures, retries | Clear model tradeoffs | Comparison fails or differences are opaque | model comparison result, child summaries | Direct |
| PERF-05 | Performance | API compatibility overhead | Inspect successful run request body | request shape, success, latency | Standard payload works cleanly | Provider-specific payload changes needed | request body in JSONL | Direct |

## Scalability

| ID | Category | Condition being tested | Scenario / workload | What to measure | Expected good signal | Expected bad signal | Evidence/artifacts | Status |
|---|---|---|---|---|---|---|---|---|
| SCALE-01 | Scalability | One document vs small corpus | Compare one medium doc to 5-10 docs | runtime, chunks/min, requests/min, failure rate | Runtime scales predictably | Runtime grows unpredictably or failures appear | Benchmark History, summaries | Direct |
| SCALE-02 | Scalability | Low workload volume | 1-3 docs sequentially | avg latency, requests/min, retries | Smooth baseline, no retries | Retries/failures under low pressure | summary JSON | Direct |
| SCALE-03 | Scalability | Moderate workload volume | 5-10 docs sequentially | chunk count, runtime, p95, failure rate | Completes without rate-limit pressure | Provider errors or degraded output | small-corpus summary | Direct |
| SCALE-04 | Scalability | Controlled concurrency / rate pressure | Conservative low-concurrency benchmark | 429s, retries, failure rate, latency shift | Explicit recoverable rate behavior | Opaque failures or unstable output | error logs, summaries | Future |
| SCALE-05 | Scalability | Offline large workload path | Batch workload after batch support exists | batch runtime, output mapping, failures | Batch handles larger workload with traceability | Batch output cannot map back to chunks | batch JSONL/output/results | Future |

## Reliability

| ID | Category | Condition being tested | Scenario / workload | What to measure | Expected good signal | Expected bad signal | Evidence/artifacts | Status |
|---|---|---|---|---|---|---|---|---|
| REL-01 | Reliability | Repeated identical runs | Repeated x3, same docs/model/scope | label changes, latency variance, failures | Labels stable or differences explainable | Unexplained label flips | repeated result, child summaries | Direct |
| REL-02 | Reliability | Invalid model ID | Bad free-form model ID, one small doc | error type, message, failure handling | Failure visible and logged | Silent failure or confusing UI | request logs, UI state | Direct |
| REL-03 | Reliability | Invalid API/base URL config | Missing key or bad base URL | setup error clarity, message | Clear actionable error | Ambiguous stack trace | UI error, notes | App-assisted |
| REL-04 | Reliability | Retry behavior | Error/transient failure workflow | retry count, final status | Bounded logged retries | Hidden or unbounded retries | request JSONL | Direct |
| REL-05 | Reliability | Partial-failure workflow | Mixed successful/failed chunk requests if condition occurs | failure count, final result clarity | Failure risk visible in result | Final result hides failed chunks | result card, debug logs | App-assisted |
| REL-06 | Reliability | Model catalog availability | Refresh `/models` multiple times | model count, snapshot success, errors | Catalog loads and snapshots save | Intermittent catalog failure | model snapshots | Direct |

## Documentation / Operational Clarity

| ID | Category | Condition being tested | Scenario / workload | What to measure | Expected good signal | Expected bad signal | Evidence/artifacts | Status |
|---|---|---|---|---|---|---|---|---|
| OPS-01 | Documentation / Ops | Fresh setup friction | Env setup, API key, billing, first request | time to first result, blockers | First inference straightforward | Billing/API setup unclear | notes, first run summary | Manual |
| OPS-02 | Documentation / Ops | Billing clarity | Review billing setup and run small request | pricing confidence, billing understanding | Usage model understandable | Threshold/pricing unclear | notes, billing screenshot | Manual |
| OPS-03 | Documentation / Ops | Model selection clarity | Use `/models` and pick screening model | catalog usability, choice confidence | Easy to choose plausible model | Many models but unclear fit | catalog snapshot, notes | App-assisted |
| OPS-04 | Documentation / Ops | Provider swap clarity | Base URL/API key/model changes only | config changes, code changes | OpenAI-compatible migration feels simple | Provider-specific rewrites needed | `.env`, request logs | Direct |
| OPS-05 | Documentation / Ops | Evidence collection clarity | Inspect saved artifacts after run | artifact completeness, discoverability | Logs/summaries/results easy to find | Evidence scattered or incomplete | `data/runs/`, Benchmark History | Direct |
| OPS-06 | Documentation / Ops | Production path clarity | Assess batch/dedicated next steps | unknowns, docs gaps, next steps | Operational path clear | Batch/dedicated path unclear | notes, plan.md | Manual |

# Report-Friendly Results Template

## Performance Results

| Test | Condition | Metrics | Result | Notes |
|---|---|---|---|---|
| PERF-01 | Short document | runtime, latency, success count | TBD |  |
| PERF-02 | Medium document | avg latency, p50, p95, max, failures | TBD |  |
| PERF-03 | Long document | total runtime, slowest chunk, retries, failures | TBD |  |
| PERF-04 | Different models | latency by model, labels, failure rate | TBD |  |
| PERF-05 | OpenAI-compatible request | request shape, latency, success | TBD |  |

## Scalability Results

| Test | Condition | Metrics | Result | Notes |
|---|---|---|---|---|
| SCALE-01 | One document vs small corpus | runtime, chunks/min, requests/min | TBD |  |
| SCALE-02 | Low workload volume | avg latency, retry count | TBD |  |
| SCALE-03 | Moderate workload volume | chunk count, p95, failure rate | TBD |  |
| SCALE-04 | Controlled concurrency | 429s, retries, failure rate | Future | Requires low-concurrency benchmark |
| SCALE-05 | Batch workload | batch runtime, output mapping, failures | Future | Requires batch support |

## Reliability Results

| Test | Condition | Metrics | Result | Notes |
|---|---|---|---|---|
| REL-01 | Repeated identical runs | label changes, latency variance, failures | TBD |  |
| REL-02 | Invalid model ID | error type, error clarity | TBD |  |
| REL-03 | Invalid API/base URL config | setup error clarity | TBD |  |
| REL-04 | Retry behavior | retry count, final status | TBD |  |
| REL-05 | Partial failure workflow | failure count, final result clarity | TBD |  |
| REL-06 | Model catalog availability | model count, snapshot success | TBD |  |

## Documentation / Ops Results

| Test | Condition | Metrics or observations | Result | Notes |
|---|---|---|---|---|
| OPS-01 | Fresh setup friction | minutes to first result, blockers | TBD |  |
| OPS-02 | Billing clarity | pricing/billing understanding | TBD |  |
| OPS-03 | Model selection clarity | catalog usability, model choice confidence | TBD |  |
| OPS-04 | Provider swap clarity | config-only vs code changes | TBD |  |
| OPS-05 | Evidence collection clarity | artifact completeness | TBD |  |
| OPS-06 | Production path clarity | batch/dedicated unknowns | TBD |  |

# Mapping From Existing Feature Tests

| Old ID | Old focus | New test(s) | Reuse / rename / new | Notes |
|---|---|---|---|---|
| TC-01 | Serverless single-document screening | PERF-01, PERF-02, PERF-03 | Reused and split | Short, medium, and long docs are separate conditions |
| TC-02 | Small-corpus throughput | SCALE-01, SCALE-03 | Reused | Reframed as scalability |
| TC-03 | Repeated-run consistency | REL-01 | Reused | Reframed as reliability |
| TC-04 | Chat-completions request shape | PERF-05, OPS-04 | Reused | Covers compatibility and ops clarity |
| TC-05 | Provider/base URL friction | OPS-04, REL-02, REL-03 | Expanded | Adds invalid config behavior |
| TC-06 | Model catalog discovery | REL-06, OPS-03 | Reused | Covers reliability and model-selection clarity |
| TC-07 | Serverless model comparison | PERF-04 | Reused | Focuses on model performance/output differences |
| TC-08 | Catalog snapshots over time | OPS-03, OPS-06 | Partially reused | Better as operational evidence |
| TC-09 | Rate-limit behavior | SCALE-04, REL-04 | Partially reused | Full version needs concurrency support |
| TC-10 | Batch JSONL export | SCALE-05 | Future | Not directly testable yet |
| TC-11 | Batch submit/poll/ingest | SCALE-05 | Future | Not directly testable yet |
| TC-12 | Prompt caching discounts | None | Future/manual | Cannot test honestly without batch/usage evidence |
| TC-13 | Dedicated screening | OPS-06 | Future | Dedicated support not implemented |
| TC-14 | Serverless vs dedicated | OPS-06 | Future | Dedicated support not implemented |
| TC-15 | Private model screening | OPS-06 | Conditional | Requires account/model access |
| TC-16 | Prototype to production | OPS-01, OPS-06 | Reused | Setup and production-path clarity |
| TC-17 | Cost/performance | PERF-02, SCALE-01, OPS-02 | Partially reused | Cost remains manual until estimator exists |
| TC-18 | Autoscaling/hardware matching | SCALE-04, OPS-06 | Mostly indirect | Do not claim internal validation |
| TC-19 | Self-service access | OPS-01, OPS-02 | Reused | Manual assessment |

# Directness And Limitations

## Direct Tests Available Now

- Short/medium/long document screening.
- Small-corpus sequential throughput.
- Repeated x3 consistency.
- Model comparison across 2-3 serverless models.
- OpenAI-compatible request inspection.
- Model catalog discovery.
- Invalid model/config error behavior.
- Artifact/evidence collection.

## App-Assisted Tests Available Now

- Partial failure interpretation.
- Cost/performance discussion using runtime and request metrics.
- Model selection clarity.
- Setup and billing notes, if manually recorded.

## Future Tests

- Controlled concurrency / rate-limit pressure.
- Batch JSONL export and batch submission.
- Serverless vs batch comparison.
- Dedicated endpoint run.
- Serverless vs dedicated comparison.
- Prompt caching discount validation.
- Private/custom model validation.

## Honesty Note

The current harness can evaluate Parasail serverless behavior well. It does not yet directly validate batch processing, dedicated endpoints, prompt caching discounts, private model deployment, or internal autoscaling/hardware matching.

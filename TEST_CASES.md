# Parasail Feature Quality Test Cases

This document defines the project’s evaluation test suite for Parasail product features. The app also renders these cases in the `Feature Test Cases` view.

## Coverage Levels

- **Direct:** The current or planned app can run the workflow and collect local evidence.
- **App-assisted:** The app collects partial evidence, but interpretation requires manual notes or future metrics.
- **Conditional:** The test depends on account access, billing visibility, private models, or exposed usage fields.
- **Indirect:** The app cannot truly test the feature; use documentation, setup notes, dashboard evidence, and benchmark observations.
- **Future direct:** The test becomes direct after the relevant feature is implemented.

## Test Cases

| ID | Feature | Coverage | Status | Test |
|---|---|---|---|---|
| TC-01 | Serverless Endpoints | Direct | Available now | Single-document serverless screening |
| TC-02 | Serverless Endpoints | Direct | Available now | Small-corpus throughput |
| TC-03 | Serverless Endpoints | Direct | Available now | Repeated-run consistency |
| TC-04 | OpenAI-Compatible API | Direct | Available now | Chat-completions request shape |
| TC-05 | OpenAI-Compatible API | Direct | Available now | Provider/base URL swap friction |
| TC-06 | Broad Model Support | Direct | Available now | Model catalog discovery |
| TC-07 | Broad Model Support | Direct | Available now | Serverless model comparison |
| TC-08 | Zero-Day / Fast Model Availability | Indirect | App-assisted | Model catalog snapshots over time |
| TC-09 | Rate-Limit Tiers / Usage Controls | App-assisted | Partial | Controlled rate-limit behavior |
| TC-10 | Batch Processing | Future direct | Not implemented | Batch JSONL export |
| TC-11 | Batch Processing | Future direct | Not implemented | Batch submit, poll, and ingest |
| TC-12 | Prompt Caching Discounts | Conditional | Not implemented | Repeated-prefix batch caching |
| TC-13 | Dedicated Instances / Endpoints | Future direct | Not implemented | Dedicated endpoint screening |
| TC-14 | Dedicated Instances / Endpoints | Future direct | Not implemented | Serverless vs dedicated comparison |
| TC-15 | Custom / Private Models | Conditional | Account-dependent | Private model screening |
| TC-16 | Rapid Prototyping to Production | Indirect | Manual assessment | Time-to-first-result and mode progression |
| TC-17 | Cost-Focused Deployment | App-assisted | Partial | Cost/performance evidence |
| TC-18 | Autoscaling / Hardware Matching | Indirect | Manual assessment | Externally visible scaling behavior |
| TC-19 | No Long-Term Contracts / Self-Service Access | Indirect | Manual assessment | Self-service setup friction |

## Recommended Execution Order

1. Refresh model catalog.
2. Run one medium document through serverless.
3. Inspect OpenAI-compatible request body.
4. Run small-corpus throughput.
5. Run repeated x3 consistency.
6. Compare two or three models.
7. Record setup/self-service notes.
8. Later, implement and run batch/dedicated tests.

The canonical structured test definitions live in `screener/test_cases.py`.

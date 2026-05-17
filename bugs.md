# Parasail Bugs And Inefficiencies

Use this file to record bugs, rough edges, unclear behavior, and operational friction encountered while testing Parasail itself. Do not use this file for bugs in the local document-screener app unless they reveal a Parasail integration issue.

## Open Items

### Billing / Setup Clarity

- Inference was blocked until billing was enabled. Parasail returned a clear API error: `Inference not allowed. Please add a valid payment method via the Parasail Web UI.`
- The billing model was not immediately obvious during setup. It required extra investigation to understand whether Parasail billing is usage-based, prepaid, threshold-based, or invoice-based.
- The main setup blocker was not the OpenAI-compatible API integration. It was understanding and enabling billing before a first successful inference call.

### Serverless Tail-Latency Variance

- Valid serverless requests generally worked, but several severe tail-latency outliers appeared during live document-screening tests:
  - Short document run: one request took `69,076 ms`.
  - Small corpus run: one request took `76,931 ms`.
  - Repeated-run consistency test: one request took `80,024 ms`.
- Medium and long document runs were otherwise much more stable, with typical p50/p95 latency around roughly `1.5-2.3s` in the recorded tests.
- This suggests Parasail serverless can work well for sequential document screening, but occasional tail-latency spikes can materially affect end-to-end runtime.

### Model Selection Ambiguity

- Parasail `/models` returned a broad model catalog, which is useful, but the catalog itself did not explain which models are best suited for relevance screening, structured extraction, or document-heavy evaluation.
- Choosing a model still required manual judgment and extra experimentation.
- Different serverless models produced different document-level labels on the same excerpt:
  - `parasail-gpt-oss-20b` returned `not_relevant`.
  - `parasail-llama-33-70b-fp8` returned `relevant`.
- This is not necessarily a Parasail bug, but it is important product friction because model choice materially changes the output of the workflow.

### Error Message Clarity

- Invalid base URL testing returned a generic `APIConnectionError: Connection error.`
- This is adequate for developer debugging, but not very explanatory for a less technical evaluator.
- Invalid model configuration failed cleanly and produced inspectable evidence, which is good. However, interpreting provider errors still requires developer context.

### Retry / Transient Failure Observability

- During valid live serverless tests, no transient provider retry behavior was observed; recorded runs had `retry_total=0`.
- Because no real transient serverless error occurred, Parasail behavior under temporary provider-side failures remains unverified.
- Rate-limit behavior also remains unverified because controlled concurrency or rate-pressure tests have not been run yet.

### Feature Coverage Gaps

- Batch processing has not been tested yet.
- Dedicated endpoints have not been tested yet.
- Prompt caching discounts have not been tested yet.
- Private/custom model deployment has not been tested yet.
- Autoscaling and hardware matching cannot be directly validated from this local app; only externally visible latency and throughput behavior can be observed.

## Resolved / Addressed

- Parasail serverless inference worked after billing was enabled.
- Parasail OpenAI-compatible chat-completions flow worked with the app by changing the base URL and API key.
- Parasail `/models` lookup worked and returned `79` models during the recorded test.
- Invalid model configuration failed cleanly and did not crash the evaluation workflow.

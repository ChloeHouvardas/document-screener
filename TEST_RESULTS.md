# Test Results

Last updated: 2026-05-16

## Automated Test Run

Command:

```bash
pytest -q
```

Result:

```text
5 passed in 0.01s
```

Compile check:

```bash
python -m compileall app.py screener tests
```

Result: passed.

## What The Automated Tests Verify

- Chunking is deterministic.
- Empty text produces no chunks.
- Feature test case IDs are unique.
- The feature test case catalog covers all requested Parasail feature areas:
  - Serverless Endpoints
  - Dedicated Instances / Endpoints
  - Batch Processing
  - OpenAI-Compatible API
  - Broad Model Support
  - Custom / Private Models
  - Rapid Prototyping to Production
  - Cost-Focused Deployment
  - Autoscaling / Hardware Matching
  - Rate-Limit Tiers / Usage Controls
  - Prompt Caching Discounts
  - Zero-Day / Fast Model Availability
  - No Long-Term Contracts / Self-Service Access
- Every feature test case defines evidence requirements and quality signals.

## App-Level Test Case Coverage

The app now includes a `Feature Test Cases` page that renders the structured catalog from `screener/test_cases.py`.

Currently available direct/app-assisted workflows:

- TC-01: Single-document serverless screening
- TC-02: Small-corpus serverless throughput
- TC-03: Repeated-run consistency
- TC-04: OpenAI-compatible request shape inspection
- TC-05: Provider/base URL swap friction
- TC-06: Model catalog discovery
- TC-07: Serverless model comparison
- TC-08: Model catalog snapshots over time
- TC-09: Partial rate-limit behavior assessment
- TC-17: Partial cost/performance evidence

Future, conditional, or manual workflows:

- TC-10 and TC-11 require batch export/submission support.
- TC-12 requires observable prompt-caching usage or billing evidence.
- TC-13 and TC-14 require dedicated endpoint support.
- TC-15 requires private/custom model account access.
- TC-16, TC-18, and TC-19 require manual evaluator notes because they assess setup friction, externally visible scaling behavior, and self-service procurement experience.

## Important Limitation

The automated test run validates the app’s local test definitions and core utility behavior. It does **not** prove live Parasail quality by itself.

Live product-quality evidence still requires running the workflows in the app and collecting saved artifacts under:

```text
data/runs/
```

Recommended live execution order:

1. Refresh Parasail model catalog.
2. Run one medium document through serverless screening.
3. Inspect the OpenAI-compatible request body in debug logs.
4. Run a small-corpus throughput test.
5. Run repeated x3 consistency.
6. Compare two or three serverless models.
7. Record setup/self-service notes manually.

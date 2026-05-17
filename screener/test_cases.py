from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class TechnicalTestCase:
    test_id: str
    category: str
    coverage_type: str
    current_status: str
    condition: str
    scenario: str
    measure: tuple[str, ...]
    expected_good_signal: str
    expected_bad_signal: str
    evidence: tuple[str, ...]
    steps: tuple[str, ...]
    old_mapping: tuple[str, ...]

    @property
    def title(self) -> str:
        return self.condition

    def to_dict(self) -> dict:
        return asdict(self)


TECHNICAL_TEST_CASES: tuple[TechnicalTestCase, ...] = (
    TechnicalTestCase(
        test_id="PERF-01",
        category="Performance",
        coverage_type="Direct",
        current_status="Available now",
        condition="Short document size",
        scenario="Upload one short TXT file producing 1-2 chunks and run serverless screening.",
        measure=("total_runtime_seconds", "latency_ms", "success_count", "output_label"),
        expected_good_signal="Fast completion, zero failures, and a clear relevance label.",
        expected_bad_signal="Slow response for tiny input, unclear label, or failed request.",
        evidence=("request JSONL", "summary JSON", "result JSON", "Screening Workflow result"),
        steps=(
            "Upload one short TXT file.",
            "Enter a focused review scope.",
            "Select one serverless model.",
            "Run screening.",
            "Inspect final label and request latency.",
        ),
        old_mapping=("TC-01",),
    ),
    TechnicalTestCase(
        test_id="PERF-02",
        category="Performance",
        coverage_type="Direct",
        current_status="Available now",
        condition="Medium document size",
        scenario="Upload one medium PDF/TXT producing 3-10 chunks and run screening.",
        measure=("total_runtime_seconds", "average_latency_ms", "p50_latency_ms", "p95_latency_ms", "max_latency_ms", "failure_count"),
        expected_good_signal="Stable median and tail latency, no failures, and a useful document-level result.",
        expected_bad_signal="High tail latency, failed chunks, or a final result that is hard to trust.",
        evidence=("run summary", "chunk decision table", "raw request logs"),
        steps=(
            "Upload one medium document.",
            "Run screening with one model.",
            "Review benchmark summary and chunk decisions.",
            "Confirm raw logs were saved.",
        ),
        old_mapping=("TC-01", "TC-17"),
    ),
    TechnicalTestCase(
        test_id="PERF-03",
        category="Performance",
        coverage_type="Direct",
        current_status="Available now",
        condition="Long document size",
        scenario="Upload one long document producing 20+ chunks and run long-document stress.",
        measure=("total_runtime_seconds", "max_latency_ms", "failure_count", "retry_total"),
        expected_good_signal="Run completes without manual recovery and slow chunks are visible.",
        expected_bad_signal="Timeouts, many failed chunks, or unclear aggregation after failures.",
        evidence=("stress run summary", "request JSONL", "chunk decision table"),
        steps=(
            "Upload a long PDF/TXT file.",
            "Run long-document stress.",
            "Review slowest chunks, failures, and final label.",
        ),
        old_mapping=("TC-01",),
    ),
    TechnicalTestCase(
        test_id="PERF-04",
        category="Performance",
        coverage_type="Direct",
        current_status="Available now",
        condition="Different serverless models",
        scenario="Run the same document set through 2-3 serverless models.",
        measure=("average_latency_ms", "p95_latency_ms", "document_labels", "failure_rate", "retry_total"),
        expected_good_signal="Model tradeoffs are visible in labels, latency, and reliability metrics.",
        expected_bad_signal="Comparison runs fail or model differences are opaque.",
        evidence=("model comparison result", "child run summaries", "request JSONL files"),
        steps=(
            "Refresh model catalog.",
            "Select two or three models.",
            "Run model comparison.",
            "Compare labels and performance metrics.",
        ),
        old_mapping=("TC-07",),
    ),
    TechnicalTestCase(
        test_id="PERF-05",
        category="Performance",
        coverage_type="Direct",
        current_status="Available now",
        condition="OpenAI-compatible request overhead",
        scenario="Inspect logged request shape and response from any successful run.",
        measure=("request_body", "success_boolean", "latency_ms"),
        expected_good_signal="Standard chat-completions payload works through Parasail without app-specific rewrites.",
        expected_bad_signal="Basic inference requires unusual provider-specific payloads.",
        evidence=("request_body field in request JSONL", "Debug evidence section"),
        steps=(
            "Run any screening workflow.",
            "Open Debug evidence.",
            "Confirm request body includes model, messages, and temperature.",
        ),
        old_mapping=("TC-04", "TC-05"),
    ),
    TechnicalTestCase(
        test_id="SCALE-01",
        category="Scalability",
        coverage_type="Direct",
        current_status="Available now",
        condition="One document vs small corpus",
        scenario="Compare one medium document against 5-10 documents.",
        measure=("total_runtime_seconds", "chunks_per_minute", "requests_per_minute", "failure_rate"),
        expected_good_signal="Runtime scales predictably with chunk count and failure rate stays near zero.",
        expected_bad_signal="Runtime grows unpredictably or failures appear under a small corpus.",
        evidence=("Benchmark History", "run summaries"),
        steps=(
            "Run one medium document.",
            "Run 5-10 documents with the same model and review scope.",
            "Compare throughput and failures.",
        ),
        old_mapping=("TC-02", "TC-17"),
    ),
    TechnicalTestCase(
        test_id="SCALE-02",
        category="Scalability",
        coverage_type="Direct",
        current_status="Available now",
        condition="Low workload volume",
        scenario="Run 1-3 documents sequentially.",
        measure=("average_latency_ms", "requests_per_minute", "retry_total"),
        expected_good_signal="Smooth baseline with no retries or failures.",
        expected_bad_signal="Retries or failures under very low pressure.",
        evidence=("summary JSON", "Benchmark History"),
        steps=(
            "Upload 1-3 documents.",
            "Run screening sequentially.",
            "Record baseline throughput and retries.",
        ),
        old_mapping=("TC-02",),
    ),
    TechnicalTestCase(
        test_id="SCALE-03",
        category="Scalability",
        coverage_type="Direct",
        current_status="Available now",
        condition="Moderate workload volume",
        scenario="Run 5-10 documents sequentially.",
        measure=("total_chunk_count", "total_runtime_seconds", "p95_latency_ms", "failure_rate"),
        expected_good_signal="Completes without rate-limit pressure and preserves traceability.",
        expected_bad_signal="Frequent provider errors or degraded output quality.",
        evidence=("small-corpus run summary", "request JSONL"),
        steps=(
            "Upload 5-10 documents.",
            "Run screening sequentially.",
            "Inspect p95 latency and failure rate.",
        ),
        old_mapping=("TC-02",),
    ),
    TechnicalTestCase(
        test_id="SCALE-04",
        category="Scalability",
        coverage_type="Future",
        current_status="Not implemented",
        condition="Controlled concurrency / rate pressure",
        scenario="Run a conservative low-concurrency benchmark after concurrency support exists.",
        measure=("429_count", "retry_total", "failure_rate", "latency_shift"),
        expected_good_signal="Rate behavior is explicit, logged, and recoverable.",
        expected_bad_signal="Opaque failures or unstable output under mild concurrency.",
        evidence=("error logs", "benchmark summaries"),
        steps=(
            "Add low-concurrency benchmark support.",
            "Run sequential baseline.",
            "Run conservative concurrency setting.",
            "Compare rate-limit errors and latency.",
        ),
        old_mapping=("TC-09", "TC-18"),
    ),
    TechnicalTestCase(
        test_id="SCALE-05",
        category="Scalability",
        coverage_type="Future",
        current_status="Not implemented",
        condition="Offline large workload path",
        scenario="Export and submit a batch workload after batch support exists.",
        measure=("batch_runtime_seconds", "output_match_rate", "failure_count"),
        expected_good_signal="Batch handles larger document workload with chunk-level traceability.",
        expected_bad_signal="Batch output cannot map back to source chunks.",
        evidence=("batch JSONL", "batch output", "normalized results"),
        steps=(
            "Implement batch JSONL export.",
            "Submit batch.",
            "Poll and ingest output.",
            "Compare normalized results with serverless.",
        ),
        old_mapping=("TC-10", "TC-11"),
    ),
    TechnicalTestCase(
        test_id="REL-01",
        category="Reliability",
        coverage_type="Direct",
        current_status="Available now",
        condition="Repeated identical runs",
        scenario="Run repeated benchmark x3 on same documents, model, and scope.",
        measure=("labels_changed_across_runs", "latency_variance", "failure_count"),
        expected_good_signal="Labels are stable or differences are explainable from responses.",
        expected_bad_signal="Unexplained document-level label flips.",
        evidence=("repeated run result", "child summaries", "request logs"),
        steps=(
            "Upload the same document set.",
            "Select one model.",
            "Run repeated benchmark x3.",
            "Inspect label stability.",
        ),
        old_mapping=("TC-03",),
    ),
    TechnicalTestCase(
        test_id="REL-02",
        category="Reliability",
        coverage_type="Direct",
        current_status="Available now",
        condition="Invalid model ID",
        scenario="Use a bad/free-form model ID and run one small document.",
        measure=("error_type", "error_message", "failure_count"),
        expected_good_signal="Failure is visible, logged, and does not corrupt other evidence.",
        expected_bad_signal="Silent failure or confusing UI state.",
        evidence=("request logs", "UI error/result state"),
        steps=(
            "Enter an invalid model override.",
            "Run one small document.",
            "Inspect error details and saved logs.",
        ),
        old_mapping=("TC-05",),
    ),
    TechnicalTestCase(
        test_id="REL-03",
        category="Reliability",
        coverage_type="App-assisted",
        current_status="Available now",
        condition="Invalid API/base URL config",
        scenario="Temporarily use invalid base URL or missing API key.",
        measure=("setup_error_clarity", "error_message"),
        expected_good_signal="Error is clear and actionable.",
        expected_bad_signal="Ambiguous stack trace or misleading status.",
        evidence=("UI error", "manual notes"),
        steps=(
            "Temporarily misconfigure base URL or API key.",
            "Attempt model refresh or screening.",
            "Record error clarity.",
        ),
        old_mapping=("TC-05",),
    ),
    TechnicalTestCase(
        test_id="REL-04",
        category="Reliability",
        coverage_type="Direct",
        current_status="Available now",
        condition="Retry behavior",
        scenario="Inspect retries during transient failures or invalid config run.",
        measure=("retry_count", "final_status", "error_type"),
        expected_good_signal="Retries are bounded and logged.",
        expected_bad_signal="Retries are hidden, unbounded, or confusing.",
        evidence=("request JSONL", "run summary"),
        steps=(
            "Run workload where an error occurs.",
            "Inspect retry_count and final status in JSONL.",
        ),
        old_mapping=("TC-09",),
    ),
    TechnicalTestCase(
        test_id="REL-05",
        category="Reliability",
        coverage_type="App-assisted",
        current_status="Available now",
        condition="Successful vs partial-failure workflows",
        scenario="Review a run with some successful and some failed chunk requests if condition occurs.",
        measure=("failure_count", "document_label", "debug_log_completeness"),
        expected_good_signal="Final result visibly reflects failure risk and raw logs are inspectable.",
        expected_bad_signal="Final result appears trustworthy despite failed chunks.",
        evidence=("result card", "debug logs"),
        steps=(
            "Run a workload that produces at least one failed chunk, or use invalid model test.",
            "Inspect final result explanation and debug evidence.",
        ),
        old_mapping=("TC-09",),
    ),
    TechnicalTestCase(
        test_id="REL-06",
        category="Reliability",
        coverage_type="Direct",
        current_status="Available now",
        condition="Model catalog availability",
        scenario="Refresh Parasail model catalog multiple times.",
        measure=("model_count", "snapshot_success", "error_type"),
        expected_good_signal="Catalog loads and snapshots save reliably.",
        expected_bad_signal="Catalog intermittently fails or is unclear.",
        evidence=("model catalog snapshots", "Benchmark History"),
        steps=(
            "Refresh Parasail models.",
            "Confirm snapshot saved.",
            "Repeat later and compare model count.",
        ),
        old_mapping=("TC-06", "TC-08"),
    ),
    TechnicalTestCase(
        test_id="OPS-01",
        category="Documentation / Ops",
        coverage_type="Manual",
        current_status="Manual assessment",
        condition="Fresh setup friction",
        scenario="Start from env setup, API key, billing, and first successful request.",
        measure=("minutes_to_first_result", "blockers", "manual_steps"),
        expected_good_signal="First inference is straightforward.",
        expected_bad_signal="Billing/API setup blocks progress without clarity.",
        evidence=("manual notes", "first run summary"),
        steps=(
            "Record setup start time.",
            "Configure env/API key/billing.",
            "Run first successful request.",
            "Record blockers.",
        ),
        old_mapping=("TC-16", "TC-19"),
    ),
    TechnicalTestCase(
        test_id="OPS-02",
        category="Documentation / Ops",
        coverage_type="Manual",
        current_status="Manual assessment",
        condition="Billing clarity",
        scenario="Review billing setup and run a small request.",
        measure=("billing_model_understood", "pricing_confidence"),
        expected_good_signal="Usage-based billing and thresholds are understandable.",
        expected_bad_signal="Billing threshold or pricing remains unclear.",
        evidence=("manual notes", "billing screenshots with secrets removed"),
        steps=(
            "Review Parasail billing UI/docs.",
            "Run a small request.",
            "Record how billing appears to work.",
        ),
        old_mapping=("TC-17", "TC-19"),
    ),
    TechnicalTestCase(
        test_id="OPS-03",
        category="Documentation / Ops",
        coverage_type="App-assisted",
        current_status="Available now",
        condition="Model selection clarity",
        scenario="Use `/models` and pick a model for document screening.",
        measure=("model_count", "model_choice_confidence"),
        expected_good_signal="Catalog makes it easy to choose plausible screening models.",
        expected_bad_signal="Many models are listed but best fit is unclear.",
        evidence=("catalog snapshot", "manual notes"),
        steps=(
            "Refresh model catalog.",
            "Select a model for screening.",
            "Record whether naming/availability helped selection.",
        ),
        old_mapping=("TC-06", "TC-08"),
    ),
    TechnicalTestCase(
        test_id="OPS-04",
        category="Documentation / Ops",
        coverage_type="Direct",
        current_status="Available now",
        condition="Provider swap clarity",
        scenario="Confirm app only needs base URL/API key/model changes.",
        measure=("config_changes_required", "code_changes_required"),
        expected_good_signal="OpenAI-compatible migration feels config-only.",
        expected_bad_signal="Provider-specific rewrites are needed.",
        evidence=(".env notes", "request logs"),
        steps=(
            "Inspect config settings.",
            "Run with Parasail base URL and selected model.",
            "Confirm workflow code does not change.",
        ),
        old_mapping=("TC-04", "TC-05"),
    ),
    TechnicalTestCase(
        test_id="OPS-05",
        category="Documentation / Ops",
        coverage_type="Direct",
        current_status="Available now",
        condition="Evidence collection clarity",
        scenario="Inspect saved artifacts after a run.",
        measure=("artifact_completeness", "artifact_discoverability"),
        expected_good_signal="Request logs, summaries, and results are easy to find.",
        expected_bad_signal="Evidence is scattered or incomplete.",
        evidence=("data/runs", "Benchmark History"),
        steps=(
            "Run screening.",
            "Open Debug evidence.",
            "Open data/runs artifacts.",
            "Verify summary, results, and request JSONL exist.",
        ),
        old_mapping=("TC-01", "TC-17"),
    ),
    TechnicalTestCase(
        test_id="OPS-06",
        category="Documentation / Ops",
        coverage_type="Manual",
        current_status="Manual assessment",
        condition="Production path clarity",
        scenario="Evaluate what remains needed for batch and dedicated use.",
        measure=("unknowns", "docs_gaps", "next_steps_clarity"),
        expected_good_signal="Next operational steps for batch/dedicated are clear.",
        expected_bad_signal="Batch/dedicated path is unclear or too manual.",
        evidence=("manual notes", "plan.md"),
        steps=(
            "Review current app gaps.",
            "Review Parasail docs/account controls.",
            "Record specific unknowns for batch and dedicated.",
        ),
        old_mapping=("TC-13", "TC-14", "TC-15", "TC-18"),
    ),
)


def test_case_rows() -> list[dict]:
    return [
        {
            "test_id": case.test_id,
            "category": case.category,
            "coverage_type": case.coverage_type,
            "current_status": case.current_status,
            "condition": case.condition,
            "scenario": case.scenario,
            "measure": ", ".join(case.measure),
            "good_signal": case.expected_good_signal,
        }
        for case in TECHNICAL_TEST_CASES
    ]


def coverage_summary_rows() -> list[dict]:
    summary: dict[tuple[str, str], int] = {}
    for case in TECHNICAL_TEST_CASES:
        key = (case.category, case.current_status)
        summary[key] = summary.get(key, 0) + 1
    return [
        {"category": category, "current_status": status, "test_count": count}
        for (category, status), count in sorted(summary.items())
    ]


# Backwards-compatible aliases for the existing Streamlit page/tests.
FEATURE_TEST_CASES = TECHNICAL_TEST_CASES

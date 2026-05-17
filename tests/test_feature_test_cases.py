from screener.test_cases import FEATURE_TEST_CASES


def test_feature_test_cases_have_unique_ids():
    ids = [case.test_id for case in FEATURE_TEST_CASES]
    assert len(ids) == len(set(ids))


def test_feature_test_cases_cover_technical_evaluation_categories():
    categories = {case.category for case in FEATURE_TEST_CASES}
    assert {
        "Performance",
        "Scalability",
        "Reliability",
        "Documentation / Ops",
    } <= categories


def test_feature_test_cases_define_evidence_and_quality_signals():
    for case in FEATURE_TEST_CASES:
        assert case.evidence
        assert case.measure
        assert case.expected_good_signal
        assert case.expected_bad_signal


def test_feature_test_cases_include_direct_and_future_coverage():
    coverage = {case.coverage_type for case in FEATURE_TEST_CASES}
    assert "Direct" in coverage
    assert "Future" in coverage

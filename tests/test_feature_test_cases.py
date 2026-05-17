from screener.test_cases import FEATURE_TEST_CASES


def test_feature_test_cases_have_unique_ids():
    ids = [case.test_id for case in FEATURE_TEST_CASES]
    assert len(ids) == len(set(ids))


def test_feature_test_cases_cover_requested_feature_areas():
    features = {case.feature for case in FEATURE_TEST_CASES}
    expected = {
        "Serverless Endpoints",
        "Dedicated Instances / Endpoints",
        "Batch Processing",
        "OpenAI-Compatible API",
        "Broad Model Support",
        "Custom / Private Models",
        "Rapid Prototyping to Production",
        "Cost-Focused Deployment",
        "Autoscaling / Hardware Matching",
        "Rate-Limit Tiers / Usage Controls",
        "Prompt Caching Discounts",
        "Zero-Day / Fast Model Availability",
        "No Long-Term Contracts / Self-Service Access",
    }
    assert expected <= features


def test_feature_test_cases_define_evidence_and_quality_signals():
    for case in FEATURE_TEST_CASES:
        assert case.evidence
        assert case.good_signal
        assert case.bad_signal

import json
from pathlib import Path

import pytest

from cimos_control.route_certification import (
    evaluate_route_eligibility,
    get_route_for_content,
    load_route_manifest,
    verify_provider_identity,
)


def _route(**overrides):
    route = {
        "content_id": "TEST-ROUTE-001",
        "channel_key": "DAAS-FACTS",
        "provider": "youtube",
        "transport": "YOUTUBE_NATIVE",
        "expected_provider_id": "UCR4q_DkHfNK6GlRFBRmjMgg",
        "expected_provider_name": "DAAS-Facts",
        "route_fit": "PASS",
        "enabled": True,
        "required_gates": [
            "final_av_qa_status",
            "typography_status",
            "source_status",
            "rights_status",
        ],
    }
    route.update(overrides)
    return route


def _evidence(**overrides):
    evidence = {
        "final_av_qa_status": "FINAL_AV_QA_PASS",
        "typography_status": "TYPOGRAPHY_QA_PASS",
        "source_status": "PASS",
        "rights_status": "PASS_ORIGINAL_GENERATED_VISUALS_AND_MUSIC",
    }
    evidence.update(overrides)
    return evidence


def test_valid_route_passes_all_fail_closed_gates():
    result = evaluate_route_eligibility(_route(), _evidence())
    assert result.passed is True
    assert result.status == "ROUTE_ELIGIBLE"
    assert result.reasons == ()


def test_missing_route_and_duplicate_route_fail_closed(tmp_path: Path):
    manifest = {"routes": [_route()]}
    path = tmp_path / "routes.json"
    path.write_text(json.dumps(manifest))
    loaded = load_route_manifest(path)
    assert get_route_for_content(loaded, "MISSING") is None

    path.write_text(json.dumps({"routes": [_route(), _route(channel_key="OTHER")]}))
    with pytest.raises(ValueError, match="duplicate content_id"):
        load_route_manifest(path)


def test_disabled_or_wrong_fit_route_is_held():
    disabled = evaluate_route_eligibility(_route(enabled=False), _evidence())
    assert disabled.passed is False
    assert "ROUTE_DISABLED" in disabled.reasons

    wrong_fit = evaluate_route_eligibility(_route(route_fit="HOLD"), _evidence())
    assert wrong_fit.passed is False
    assert "ROUTE_FIT_NOT_PASS" in wrong_fit.reasons


def test_missing_or_failed_required_evidence_is_held():
    result = evaluate_route_eligibility(_route(), _evidence(final_av_qa_status="FINAL_AV_QA_FAIL"))
    assert result.passed is False
    assert "GATE_FAILED:final_av_qa_status" in result.reasons

    missing = _evidence()
    missing.pop("source_status")
    result = evaluate_route_eligibility(_route(), missing)
    assert result.passed is False
    assert "GATE_MISSING:source_status" in result.reasons


def test_provider_identity_must_match_expected_provider_id():
    assert verify_provider_identity(_route(), "UCR4q_DkHfNK6GlRFBRmjMgg") is True
    with pytest.raises(RuntimeError, match="provider identity mismatch"):
        verify_provider_identity(_route(), "WRONG")


def test_vn004_is_not_authorized_by_default_manifest():
    manifest = load_route_manifest(Path("ops/routes/publish_routes.json"))
    assert get_route_for_content(manifest, "VN-004-AUTO") is None

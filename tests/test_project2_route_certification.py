import pytest

from cimos_control.project2_route_certification import (
    evaluate_publish_eligibility,
    load_route_manifest,
)


def _manifest():
    return load_route_manifest({
        "version": 1,
        "routes": [
            {
                "route_id": "project2-royal7-facebook",
                "channel_key": "ROYAL7_FACEBOOK",
                "platform": "facebook",
                "expected_provider_identity": "ROYAL7_PAGE_ID",
                "content_domains": ["small_business"],
                "primary_transport": "META_NATIVE",
                "fallback_transport": "BUFFER",
                "required_credentials": ["META_PAGE_ID", "META_PAGE_ACCESS_TOKEN"],
                "provider_verified": True,
                "enabled": True,
            }
        ],
    })


def _job():
    return {
        "content_id": "VN-004-AUTO",
        "quality_standard": "CIMOS-QUALITY-VNEXT-1.0",
        "qa_approved": True,
    }


def _render():
    return {
        "final_av_qa_status": "FINAL_AV_QA_PASS",
        "rights_status": "PASS_ORIGINAL_GENERATED_VISUALS_AND_MUSIC",
        "source_evidence": {"status": "PASS"},
        "typography_evidence": {"status": "TYPOGRAPHY_QA_PASS", "passed": True},
    }


def _decision():
    return {
        "content_id": "VN-004-AUTO",
        "route_id": "project2-royal7-facebook",
        "content_domain": "small_business",
        "route_fit_status": "PASS",
    }


def _auth():
    return {
        "route_id": "project2-royal7-facebook",
        "provider_identity": "ROYAL7_PAGE_ID",
        "authorized_credentials": ["META_PAGE_ID", "META_PAGE_ACCESS_TOKEN"],
        "provider_verified": True,
    }


def test_exact_route_identity_and_all_quality_gates_are_publish_eligible():
    result = evaluate_publish_eligibility(_job(), _render(), _manifest(), _decision(), _auth())
    assert result.status == "PUBLISH_ELIGIBLE"
    assert result.eligible is True
    assert result.reasons == ()
    assert result.route_id == "project2-royal7-facebook"


@pytest.mark.parametrize(
    "mutator,expected_reason",
    [
        (lambda job, render, decision, auth, manifest: decision.update(route_fit_status="HOLD"), "ROUTE_FIT_NOT_PASS"),
        (lambda job, render, decision, auth, manifest: decision.update(route_id="unknown-route"), "ROUTE_NOT_FOUND"),
        (lambda job, render, decision, auth, manifest: auth.update(provider_identity="WRONG_PAGE"), "PROVIDER_IDENTITY_MISMATCH"),
        (lambda job, render, decision, auth, manifest: auth.update(authorized_credentials=[]), "REQUIRED_CREDENTIALS_NOT_AUTHORIZED"),
        (lambda job, render, decision, auth, manifest: auth.update(provider_verified=False), "AUTH_PROVIDER_NOT_VERIFIED"),
        (lambda job, render, decision, auth, manifest: render.update(final_av_qa_status="FINAL_AV_QA_FAIL"), "FINAL_AV_QA_NOT_PASS"),
        (lambda job, render, decision, auth, manifest: render.update(rights_status="HOLD"), "RIGHTS_NOT_PASS"),
        (lambda job, render, decision, auth, manifest: render["source_evidence"].update(status="HOLD"), "SOURCE_EVIDENCE_NOT_PASS"),
        (lambda job, render, decision, auth, manifest: render["typography_evidence"].update(status="TYPOGRAPHY_QA_FAIL"), "TYPOGRAPHY_NOT_PASS"),
        (lambda job, render, decision, auth, manifest: job.update(content_id=""), "CONTENT_ID_MISSING"),
        (lambda job, render, decision, auth, manifest: decision.update(content_domain="science"), "CONTENT_DOMAIN_NOT_ALLOWED"),
    ],
)
def test_route_gate_fails_closed_for_every_missing_or_mismatched_requirement(mutator, expected_reason):
    job, render, decision, auth, manifest = _job(), _render(), _decision(), _auth(), _manifest()
    mutator(job, render, decision, auth, manifest)
    result = evaluate_publish_eligibility(job, render, manifest, decision, auth)
    assert result.status == "PUBLISH_HOLD"
    assert result.eligible is False
    assert expected_reason in result.reasons


def test_manifest_rejects_duplicate_route_ids_and_unsupported_transport():
    route = {
        "route_id": "dup",
        "channel_key": "ROYAL7_FACEBOOK",
        "platform": "facebook",
        "expected_provider_identity": "ROYAL7_PAGE_ID",
        "content_domains": ["small_business"],
        "primary_transport": "META_NATIVE",
        "fallback_transport": "BUFFER",
        "required_credentials": [],
        "provider_verified": False,
        "enabled": True,
    }
    with pytest.raises(ValueError, match="duplicate route_id"):
        load_route_manifest({"version": 1, "routes": [route, dict(route)]})

    bad = dict(route, route_id="bad", primary_transport="MAKE")
    with pytest.raises(ValueError, match="primary_transport"):
        load_route_manifest({"version": 1, "routes": [bad]})

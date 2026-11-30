from pathlib import Path

WF = Path(".github/workflows/hosted-producer-renderer-v1.yml").read_text(encoding="utf-8")


def test_git_commit_failures_are_never_swallowed():
    assert "|| exit 0" not in WF


def test_claim_must_be_persisted_before_render():
    assert "CLAIM_NOT_PERSISTED" in WF
    claim = WF.index("Persist claim before render")
    assert WF.index("CLAIM_NOT_PERSISTED") > claim
    assert WF.index("CLAIM_NOT_PERSISTED") < WF.index("Render, durable-stage, and callback")


def test_r2_verification_compares_bytes_not_only_status():
    assert "R2 byte mismatch" in WF
    assert "sha256sum" in WF
    assert "|| true" not in WF[WF.index("R2 verification failed") - 400: WF.index("R2 byte mismatch") + 200]


def test_workflow_still_has_no_make_claim_dependency():
    assert "CIMOS_RENDER_CLAIM_URL" not in WF

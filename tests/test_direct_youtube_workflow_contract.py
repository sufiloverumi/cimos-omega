from pathlib import Path


WORKFLOW = Path(".github/workflows/direct-youtube-publish.yml")


def workflow_text() -> str:
    return WORKFLOW.read_text(encoding="utf-8")


def test_direct_youtube_workflow_does_not_hardcode_stale_manifest():
    text = workflow_text()
    assert "makeoff_youtube_publish_manifest_2026-09-09.json" not in text
    assert "manifest_path:" in text
    assert "${{ inputs.manifest_path }}" in text


def test_direct_youtube_workflow_requires_provider_ledger_before_success():
    text = workflow_text()
    assert "--ledger-dir" in text
    assert ".cimos-provider-ledger" in text
    assert "ops/provider_ledger" in text
    assert "contents: write" in text
    assert "persist provider verification ledger" in text.lower()


def test_direct_youtube_workflow_keeps_auditable_provider_evidence():
    text = workflow_text()
    assert "youtube-provider-evidence-DAAS-FACTS" in text
    assert "provider-ledger-DAAS-FACTS" in text

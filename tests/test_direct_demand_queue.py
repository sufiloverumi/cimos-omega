from datetime import datetime, timedelta, timezone
from pathlib import Path

from cimos_control.durable_demand_claim import claim_next_demand


def test_claims_first_next_required_and_marks_claimed():
    ledger = {
        "demands": [
            {"demand_id": "D-001", "channel_key": "DAAS-FACTS", "generation_state": "NEXT_REQUIRED", "priority": "HIGH", "producer_attempt": 0},
            {"demand_id": "D-002", "channel_key": "DAAS-LIVE", "generation_state": "NEXT_REQUIRED", "priority": "NORMAL", "producer_attempt": 0},
        ]
    }
    now = datetime(2026, 9, 10, 6, 0, tzinfo=timezone.utc)

    claim = claim_next_demand(ledger, now=now)

    assert claim is ledger["demands"][0]
    assert claim["generation_state"] == "CLAIMED"
    assert claim["producer_stage"] == "CLAIMED"
    assert claim["producer_attempt"] == 1
    assert claim["claim_token"].startswith("D-001:")
    assert ledger["demands"][1]["generation_state"] == "NEXT_REQUIRED"


def test_returns_none_for_explicit_no_job_condition():
    ledger = {
        "demands": [
            {"demand_id": "D-001", "channel_key": "DAAS-FACTS", "generation_state": "RENDERED_READY"},
            {"demand_id": "D-002", "channel_key": "DAAS-LIVE", "generation_state": "MAKEOFF_STAGED"},
        ]
    }

    assert claim_next_demand(ledger) is None


def test_reclaims_stale_claim_but_not_fresh_claim():
    now = datetime(2026, 9, 10, 6, 0, tzinfo=timezone.utc)
    stale = (now - timedelta(hours=3)).isoformat()
    fresh = (now - timedelta(minutes=5)).isoformat()
    ledger = {
        "demands": [
            {"demand_id": "D-001", "channel_key": "DAAS-FACTS", "generation_state": "CLAIMED", "claimed_at": stale, "priority": "HIGH", "producer_attempt": 1},
            {"demand_id": "D-002", "channel_key": "DAAS-LIVE", "generation_state": "CLAIMED", "claimed_at": fresh, "priority": "HIGH", "producer_attempt": 1},
        ]
    }

    claim = claim_next_demand(ledger, now=now, lease_seconds=3600)

    assert claim["demand_id"] == "D-001"
    assert claim["producer_attempt"] == 2
    assert ledger["demands"][1]["generation_state"] == "CLAIMED"


def test_hosted_renderer_has_no_make_claim_dependency():
    workflow = Path(".github/workflows/hosted-producer-renderer-v1.yml").read_text(encoding="utf-8")

    assert "Claim one durable demand without Make" in workflow
    assert "ops/production_demand_ledger.json" in workflow
    assert "CIMOS_RENDER_CLAIM_URL" not in workflow
    assert "default_ack:accepted" not in workflow
    assert "durable_ledger:NO_JOB" in workflow


def test_hosted_renderer_uploads_certified_outbox_to_verified_r2_urls():
    workflow = Path(".github/workflows/hosted-producer-renderer-v1.yml").read_text(encoding="utf-8")

    assert "Upload certified durable outbox to R2" in workflow
    assert "R2_PUBLIC_BASE" in workflow
    assert 'aws s3 cp "$media"' in workflow
    assert "r2_verified" in workflow

from __future__ import annotations

from datetime import datetime, timezone

from cimos_control.durable_demand_claim import claim_next_demand, ensure_successor


def test_claim_next_demand_claims_only_next_required():
    ledger = {
        "demands": [
            {"demand_id": "DONE-1", "channel_key": "DAAS-FACTS", "generation_state": "RENDERED_READY", "producer_attempt": 1},
            {"demand_id": "NEXT-1", "channel_key": "DAAS-LIVE", "generation_state": "NEXT_REQUIRED", "producer_attempt": 0},
        ]
    }

    claim = claim_next_demand(ledger, now=datetime(2026, 9, 10, 3, 0, tzinfo=timezone.utc))

    assert claim is not None
    assert claim["demand_id"] == "NEXT-1"
    assert claim["channel_key"] == "DAAS-LIVE"
    assert claim["generation_state"] == "CLAIMED"
    assert claim["producer_attempt"] == 1
    assert claim["claim_token"].startswith("NEXT-1:")
    assert ledger["demands"][0]["generation_state"] == "RENDERED_READY"


def test_claim_next_demand_returns_none_when_inventory_has_no_demand():
    ledger = {
        "demands": [
            {"demand_id": "BOOT-001", "channel_key": "DAAS-CLIPS", "generation_state": "RENDERED_READY", "producer_attempt": 1},
            {"demand_id": "BOOT-012", "channel_key": "DAAS-FACTS", "generation_state": "MAKEOFF_STAGED", "producer_attempt": 3},
        ]
    }

    assert claim_next_demand(ledger, now=datetime(2026, 9, 10, 3, 0, tzinfo=timezone.utc)) is None


def test_stale_claim_is_recovered_and_reclaimed():
    ledger = {
        "demands": [
            {
                "demand_id": "STALE-1",
                "channel_key": "DAAS-REVIEWS",
                "generation_state": "CLAIMED",
                "producer_attempt": 1,
                "claimed_at": "2026-09-10T00:00:00+00:00",
            }
        ]
    }

    claim = claim_next_demand(
        ledger,
        now=datetime(2026, 9, 10, 3, 0, tzinfo=timezone.utc),
        lease_seconds=3600,
    )

    assert claim is not None
    assert claim["demand_id"] == "STALE-1"
    assert claim["producer_attempt"] == 2
    assert claim["blocked_reason"] == "STALE_CLAIM_RECOVERED"


def test_ensure_successor_is_idempotent_per_trigger_video():
    ledger = {"demands": []}

    first = ensure_successor(
        ledger,
        channel_key="DAAS-FACTS",
        trigger_video_id="z0v7TKoJHbg",
        detected_at="2026-09-10T03:00:00Z",
    )
    second = ensure_successor(
        ledger,
        channel_key="DAAS-FACTS",
        trigger_video_id="z0v7TKoJHbg",
        detected_at="2026-09-10T03:05:00Z",
    )

    assert first["demand_id"] == second["demand_id"]
    assert len(ledger["demands"]) == 1
    assert first["generation_state"] == "NEXT_REQUIRED"


def test_exhausted_stale_claim_is_quarantined_instead_of_reclaimed_forever():
    ledger = {
        "demands": [
            {
                "demand_id": "STALE-LOOP",
                "channel_key": "DAAS-FACTS",
                "generation_state": "CLAIMED",
                "producer_attempt": 3,
                "claimed_at": "2026-09-10T00:00:00Z",
            },
            {
                "demand_id": "NEXT-HEALTHY",
                "channel_key": "DAAS-BUSINESS",
                "generation_state": "NEXT_REQUIRED",
                "producer_attempt": 0,
            },
        ]
    }

    claim = claim_next_demand(
        ledger,
        now=datetime(2026, 9, 10, 3, 0, tzinfo=timezone.utc),
        lease_seconds=3600,
        max_attempts=3,
    )

    assert claim is not None
    assert claim["demand_id"] == "NEXT-HEALTHY"
    stale = ledger["demands"][0]
    assert stale["generation_state"] == "QUARANTINED"
    assert stale["producer_stage"] == "QUARANTINED"
    assert stale["blocked_reason"] == "PRODUCER_ATTEMPTS_EXHAUSTED"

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


def test_ensure_inventory_bootstraps_empty_active_channels_idempotently():
    from cimos_control.durable_demand_claim import ensure_inventory
    ledger={"demands":[]}
    channels=["SIGNAL-FILES","MONEY-SYSTEMS","DAAS-SIDE-HUSTLES"]
    created=ensure_inventory(ledger, channel_keys=channels, detected_at="2026-09-18T17:00:00Z", minimum=1)
    assert len(created)==3
    assert {x["channel_key"] for x in created}==set(channels)
    assert all(x["generation_state"]=="NEXT_REQUIRED" for x in created)
    again=ensure_inventory(ledger, channel_keys=channels, detected_at="2026-09-18T17:01:00Z", minimum=1)
    assert again==[]
    assert len(ledger["demands"])==3


def test_ensure_inventory_replenishes_when_only_terminal_work_exists():
    from cimos_control.durable_demand_claim import ensure_inventory
    ledger={"demands":[{"demand_id":"OLD","channel_key":"DAAS-FACTS","generation_state":"QUARANTINED"}]}
    created=ensure_inventory(ledger, channel_keys=["DAAS-FACTS"], detected_at="2026-09-18T17:00:00Z", minimum=1)
    assert len(created)==1
    assert created[0]["channel_key"]=="DAAS-FACTS"
    assert created[0]["trigger_source"]=="AUTO_FILLER_INVENTORY"


def test_ensure_inventory_counts_legacy_alias_as_same_route():
    from cimos_control.durable_demand_claim import ensure_inventory
    ledger={"demands":[{"demand_id":"OLD","channel_key":"DAAS-SIDEHUSTLES","generation_state":"RENDERED_READY"}]}
    created=ensure_inventory(ledger,channel_keys=["DAAS-SIDE-HUSTLES"],detected_at="2026-09-18T18:00:00Z",minimum=1)
    assert created==[]

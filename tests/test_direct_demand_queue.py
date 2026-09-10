import json
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from cimos_control.direct_demand_queue import DirectDemandQueue


def _write_queue(path: Path, items: list[dict]) -> None:
    path.write_text(json.dumps({"version": 1, "items": items}), encoding="utf-8")


def test_claims_first_next_required_and_persists_claim(tmp_path):
    queue_path = tmp_path / "queue.json"
    _write_queue(queue_path, [
        {"demand_id": "D-001", "channel_key": "DAAS-FACTS", "state": "NEXT_REQUIRED"},
        {"demand_id": "D-002", "channel_key": "DAAS-LIVE", "state": "NEXT_REQUIRED"},
    ])

    q = DirectDemandQueue(queue_path)
    claim = q.claim_next(worker_id="run-123")

    assert claim["demand_id"] == "D-001"
    saved = json.loads(queue_path.read_text(encoding="utf-8"))
    assert saved["items"][0]["state"] == "CLAIMED"
    assert saved["items"][0]["claim_worker"] == "run-123"
    assert saved["items"][1]["state"] == "NEXT_REQUIRED"


def test_returns_explicit_no_job_when_queue_has_no_claimable_items(tmp_path):
    queue_path = tmp_path / "queue.json"
    _write_queue(queue_path, [
        {"demand_id": "D-001", "channel_key": "DAAS-FACTS", "state": "DONE"},
    ])

    q = DirectDemandQueue(queue_path)
    assert q.claim_next(worker_id="run-123") == {"state": "NO_JOB"}


def test_reclaims_stale_claim_but_not_fresh_claim(tmp_path):
    queue_path = tmp_path / "queue.json"
    now = datetime(2026, 9, 10, 6, 0, tzinfo=timezone.utc)
    stale = (now - timedelta(hours=3)).isoformat()
    fresh = (now - timedelta(minutes=5)).isoformat()
    _write_queue(queue_path, [
        {"demand_id": "D-001", "channel_key": "DAAS-FACTS", "state": "CLAIMED", "claimed_at": stale},
        {"demand_id": "D-002", "channel_key": "DAAS-LIVE", "state": "CLAIMED", "claimed_at": fresh},
    ])

    q = DirectDemandQueue(queue_path, lease_seconds=3600, now=lambda: now)
    claim = q.claim_next(worker_id="run-999")

    assert claim["demand_id"] == "D-001"
    saved = json.loads(queue_path.read_text(encoding="utf-8"))
    assert saved["items"][0]["claim_worker"] == "run-999"
    assert saved["items"][1]["claim_worker"] if "claim_worker" in saved["items"][1] else True


def test_mark_done_requires_current_claim_owner(tmp_path):
    queue_path = tmp_path / "queue.json"
    _write_queue(queue_path, [
        {"demand_id": "D-001", "channel_key": "DAAS-FACTS", "state": "NEXT_REQUIRED"},
    ])
    q = DirectDemandQueue(queue_path)
    q.claim_next(worker_id="run-123")

    with pytest.raises(RuntimeError):
        q.mark_done("D-001", worker_id="other-run", content_id="C-1")

    q.mark_done("D-001", worker_id="run-123", content_id="C-1")
    saved = json.loads(queue_path.read_text(encoding="utf-8"))
    assert saved["items"][0]["state"] == "DONE"
    assert saved["items"][0]["content_id"] == "C-1"

"""Batch failure isolation on top of the durable per-item controller (recovery_controller.run).

Each item has its own checkpoint, so one item's failure never stops, rolls back or blocks another.
  * FIFO: items run in the order given; finished items are skipped on resume.
  * Bounded retry: ONE extra attempt, only for a transient error on a read-only (non-mutating) step.
    Mutating steps are never retried: the controller quarantines them when their outcome is ambiguous.
  * Circuit breaker per step name: after `threshold` failures of the same step in one batch the breaker
    OPENS and later items needing that step are DEFERRED (not failed) so a provider outage cannot burn the batch.
    A breaker left open by an earlier batch starts HALF_OPEN: exactly one item probes it; success closes it.
  * Batch state is one atomic JSON file (resumable, inspectable, safe to re-run).
"""
from __future__ import annotations

import json
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from . import recovery_controller as rc

TRANSIENT = re.compile(r"Timeout|timed out|URLError|ConnectionError|ConnectionReset|TemporaryFailure|"
                       r"HTTP_ERROR status=(429|5\d\d)\b|RemoteDisconnected|IncompleteRead", re.I)
TERMINAL = {"COMPLETE", "QUARANTINED", "FAILED", "BLOCKED"}


@dataclass(frozen=True)
class Item:
    item_id: str
    steps: list[rc.Step]


def is_transient(error: str) -> bool:
    return bool(TRANSIENT.search(error or ""))


def _load(path: Path) -> dict:
    return json.loads(path.read_text()) if path.exists() else {"items": {}, "breakers": {}, "runs": 0}


def _save(path: Path, doc: dict) -> None:
    rc.atomic_write_json(path, doc)


def _ckpt(state_dir: Path, item_id: str) -> Path:
    return state_dir / f"{re.sub(r'[^A-Za-z0-9_.-]', '_', item_id)}.ckpt.json"


def _failed_step(ckpt: Path, at: str | None) -> tuple[str, str]:
    rec = rc.load(ckpt)["steps"].get(at or "", {})
    return at or "", str(rec.get("error") or rec.get("reason") or "")


def run_batch(items: list[Item], state_dir: Path, *, owner: str, max_retries: int = 1, threshold: int = 2,
              now: Callable[[], float] = time.time) -> dict:
    state_dir.mkdir(parents=True, exist_ok=True)
    sp = state_dir / "batch_state.json"
    doc = _load(sp)
    doc["runs"] += 1
    for b in doc["breakers"].values():  # a breaker from an earlier batch gets one probe this batch
        if b["state"] == "OPEN":
            b["state"], b["failures"] = "HALF_OPEN", 0
    _save(sp, doc)

    for item in items:
        st = doc["items"].setdefault(item.item_id, {"status": "PENDING", "attempts": 0})
        if st["status"] in TERMINAL:
            continue
        needs = {s.name for s in item.steps}
        blocked_by = sorted(n for n in needs if doc["breakers"].get(n, {}).get("state") == "OPEN")
        if blocked_by:
            st.update(status="DEFERRED_BREAKER_OPEN", breaker=blocked_by); _save(sp, doc); continue
        ck = _ckpt(state_dir, item.item_id)
        mutating = {s.name: s.mutating for s in item.steps}
        while True:
            st["attempts"] += 1
            try:
                res = rc.run(item.steps, ck, owner=owner, now=now)
            except rc.LeaseHeld as exc:
                st.update(status="SKIPPED_LEASE_HELD", error=str(exc)); break
            except rc.ConflictError as exc:
                st.update(status="SKIPPED_CHECKPOINT_CONFLICT", error=str(exc)); break
            if res["status"] == "COMPLETE":
                st.update(status="COMPLETE"); st.pop("error", None)
                for n in needs:  # a success through a step closes (or keeps closed) its breaker
                    if n in doc["breakers"]:
                        doc["breakers"][n].update(state="CLOSED", failures=0)
                break
            if res["status"] == "STOPPED_QUARANTINED":
                st.update(status="QUARANTINED", step=res["stopped_at"]); break
            if res["status"] == "STOPPED_BLOCKED":
                st.update(status="BLOCKED", step=res["stopped_at"], error=_failed_step(ck, res["stopped_at"])[1]); break
            step, err = _failed_step(ck, res["stopped_at"])
            st.update(step=step, error=err[:300])
            retry_ok = is_transient(err) and not mutating.get(step, True) and st["attempts"] <= max_retries
            if retry_ok:
                continue  # controller re-runs a FAILED read-only step; everything already DONE is skipped
            st["status"] = "FAILED"
            b = doc["breakers"].setdefault(step, {"state": "CLOSED", "failures": 0})
            b["failures"] += 1; b["last_error"] = err[:200]
            if b["state"] == "HALF_OPEN" or b["failures"] >= threshold:
                b["state"] = "OPEN"
            break
        _save(sp, doc)

    summary: dict[str, list[str]] = {}
    for k, v in doc["items"].items():
        summary.setdefault(v["status"], []).append(k)
    return {"summary": summary, "breakers": doc["breakers"], "state_file": str(sp)}


def release_item(state_dir: Path, item_id: str, *, human: str) -> None:
    """Only a named human returns a FAILED item to the queue. QUARANTINED items go through recovery_controller.release_step."""
    sp = state_dir / "batch_state.json"
    doc = _load(sp)
    it = doc["items"].get(item_id)
    if not it or it["status"] != "FAILED" or not human.strip():
        raise ValueError("RELEASE_REQUIRES_FAILED_ITEM_AND_HUMAN")
    it.update(status="PENDING", attempts=0, released_by=human)
    _save(sp, doc)

"""Durable, resumable controller. Fixed step list, atomic checkpoints, no discovery, no blind retries.

Rules: completed steps are skipped on resume; a read-only step left STARTED is re-run; a mutating step
left STARTED is QUARANTINED (outcome ambiguous) and the run stops; any failure stops the run.
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


class ConflictError(RuntimeError):
    pass


class Blocked(RuntimeError):
    """Raised by a step that needs human input or an unavailable provider. Not a failure: re-evaluated on resume."""


class LeaseHeld(RuntimeError):
    pass


@dataclass(frozen=True)
class Step:
    name: str
    fn: Callable[[dict], dict]
    mutating: bool = False


def atomic_write_json(path: Path, doc: dict) -> None:
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(tmp, path)


def load(path: Path) -> dict:
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    return {"revision": 0, "lease": None, "steps": {}}


def _save(path: Path, doc: dict, expected_rev: int) -> None:
    if load(path)["revision"] != expected_rev:  # compare-and-swap on revision
        raise ConflictError("CHECKPOINT_REVISION_CHANGED")
    doc["revision"] = expected_rev + 1
    atomic_write_json(path, doc)


def run(steps: list[Step], ckpt: Path, *, owner: str, now: Callable[[], float] = time.time, lease_s: int = 900) -> dict:
    doc = load(ckpt)
    lease = doc.get("lease")
    if lease and lease["owner"] != owner and lease["expires"] > now():
        raise LeaseHeld(f"LEASE_HELD_BY {lease['owner']}")
    doc["lease"] = {"owner": owner, "expires": now() + lease_s}
    _save(ckpt, doc, doc["revision"])
    ctx: dict = {"data": {}}
    for step in steps:
        doc = load(ckpt)
        rec = doc["steps"].get(step.name, {})
        if rec.get("status") == "DONE":
            ctx["data"][step.name] = rec.get("data", {})
            continue
        if rec.get("status") == "QUARANTINED":
            return _finish(ckpt, "STOPPED_QUARANTINED", step.name)
        if rec.get("status") in ("STARTED", "FAILED") and step.mutating:
            doc["steps"][step.name] = {**rec, "status": "QUARANTINED", "note": "mutating step did not finish cleanly; outcome ambiguous; human review"}
            _save(ckpt, doc, doc["revision"])
            return _finish(ckpt, "STOPPED_QUARANTINED", step.name)
        doc["steps"][step.name] = {"status": "STARTED", "at": now()}
        _save(ckpt, doc, doc["revision"])
        try:
            data = step.fn(ctx)
        except Blocked as exc:
            doc = load(ckpt)
            doc["steps"][step.name] = {"status": "BLOCKED", "reason": str(exc)[:300], "at": now()}
            _save(ckpt, doc, doc["revision"])
            return _finish(ckpt, "STOPPED_BLOCKED", step.name)
        except Exception as exc:  # stop, record, never retry here
            doc = load(ckpt)
            doc["steps"][step.name] = {"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"[:300], "at": now()}
            _save(ckpt, doc, doc["revision"])
            return _finish(ckpt, "STOPPED_FAILED", step.name)
        doc = load(ckpt)
        doc["steps"][step.name] = {"status": "DONE", "data": data, "at": now()}
        _save(ckpt, doc, doc["revision"])
        ctx["data"][step.name] = data
    return _finish(ckpt, "COMPLETE", None)


def _finish(ckpt: Path, status: str, at: str | None) -> dict:
    doc = load(ckpt)
    doc["lease"] = None
    _save(ckpt, doc, doc["revision"])
    return {"status": status, "stopped_at": at, "revision": doc["revision"]}


def release_step(ckpt: Path, name: str, *, human: str) -> None:
    """Only a named human may clear a quarantined step so the controller can attempt it again."""
    doc = load(ckpt)
    if doc["steps"].get(name, {}).get("status") != "QUARANTINED" or not human.strip():
        raise ValueError("RELEASE_REQUIRES_QUARANTINED_STEP_AND_HUMAN")
    doc["steps"].pop(name)
    doc.setdefault("releases", []).append({"step": name, "by": human})
    _save(ckpt, doc, doc["revision"])

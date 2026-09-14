from __future__ import annotations

import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from cimos_control.monetization_feedback_gate import should_suppress_candidate
from cimos_control.monetization_gate import OpportunityEvidence, score_opportunity


class AutopilotError(RuntimeError):
    pass


def _normalized(text: object) -> str:
    return " ".join(str(text or "").strip().lower().split())


def _content_id(job: dict[str, Any]) -> str:
    material = "|".join(
        [
            _normalized(job.get("job_id")),
            _normalized(job.get("topic")),
            _normalized(job.get("editorial_angle")),
            _normalized(job.get("script")),
        ]
    )
    digest = hashlib.sha256(material.encode("utf-8")).hexdigest()[:12].upper()
    return f"CIMOS-FACTS-AUTO-{digest}"


def _apply_monetization_gate(job: dict[str, Any]) -> None:
    if job.get("test_fixture") is True:
        job["monetization_score"] = None
        job["monetization_decision"] = "TEST_FIXTURE"
        return
    raw = job.get("monetization_evidence")
    if not isinstance(raw, dict):
        raise AutopilotError("monetization_evidence is required for production jobs")
    required = (
        "demand",
        "hook",
        "utility",
        "novelty",
        "source_authority",
        "visual_potential",
        "channel_fit",
    )
    missing = [key for key in required if key not in raw]
    if missing:
        raise AutopilotError("monetization_evidence missing: " + ",".join(missing))
    try:
        decision = score_opportunity(OpportunityEvidence(**{key: raw[key] for key in required}))
    except (TypeError, ValueError) as exc:
        raise AutopilotError(f"invalid monetization_evidence: {exc}") from exc
    job["monetization_score"] = decision.score
    job["monetization_decision"] = decision.decision
    if decision.decision != "PRODUCE":
        raise AutopilotError(
            f"MONETIZATION_GATE HOLD: score={decision.score:.2f} decision={decision.decision}"
        )


def validate_job(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise AutopilotError("job must be an object")
    job = dict(raw)
    if str(job.get("channel_key", "")).strip().upper() != "DAAS-FACTS":
        raise AutopilotError("job channel must be DAAS-FACTS")
    job_id = str(job.get("job_id", "")).strip()
    if not job_id:
        raise AutopilotError("job_id is required")
    script = str(job.get("script", "")).strip()
    word_count = len(script.split())
    if not 130 <= word_count <= 150:
        raise AutopilotError(f"script must contain 130-150 words; got {word_count}")
    hook = str(job.get("hook", "")).strip()
    if not hook:
        raise AutopilotError("hook is required")
    if len(hook.split()) > 14:
        raise AutopilotError("hook must stay concise")
    sources = job.get("sources")
    if not isinstance(sources, list) or len([x for x in sources if str(x).strip()]) < 2:
        raise AutopilotError("at least two source references are required")
    beats = job.get("beats")
    if not isinstance(beats, list) or len(beats) != 7:
        raise AutopilotError("exactly seven semantic beats are required")
    signatures: set[str] = set()
    for index, beat in enumerate(beats, start=1):
        if not isinstance(beat, dict):
            raise AutopilotError(f"beat {index} must be an object")
        for key in ("headline", "body", "caption"):
            if not str(beat.get(key, "")).strip():
                raise AutopilotError(f"beat {index} missing {key}")
        signature = _normalized(f"{beat['headline']} {beat['body']} {beat['caption']}")
        if signature in signatures:
            raise AutopilotError("scene beat collision")
        signatures.add(signature)
    for key in ("topic", "editorial_angle", "title", "description"):
        if not str(job.get(key, "")).strip():
            raise AutopilotError(f"{key} is required")
    not_before = str(job.get("not_before", "")).strip()
    if not_before:
        try:
            parsed = datetime.fromisoformat(not_before.replace("Z", "+00:00"))
        except ValueError as exc:
            raise AutopilotError("not_before must be ISO 8601") from exc
        if parsed.tzinfo is None:
            raise AutopilotError("not_before must include a timezone")
    _apply_monetization_gate(job)
    job["channel_key"] = "DAAS-FACTS"
    job["word_count"] = word_count
    job["content_id"] = _content_id(job)
    job["script_fingerprint"] = hashlib.sha256(_normalized(script).encode("utf-8")).hexdigest()
    return job


def _load_json_objects(base: Path, kind: str) -> list[dict[str, Any]]:
    if not base.is_dir():
        return []
    records: list[dict[str, Any]] = []
    for path in sorted(base.glob("*.json")):
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise AutopilotError(f"invalid Monetization Lab {kind} record {path}: {exc}") from exc
        if not isinstance(payload, dict):
            raise AutopilotError(f"invalid Monetization Lab {kind} record {path}: expected object")
        records.append(payload)
    return records


def _load_persisted_learning(root: Path | None = None) -> list[dict[str, Any]]:
    base = (root or Path.cwd()) / "ops/monetization_lab/DAAS-FACTS/learning"
    return _load_json_objects(base, "learning")


def _load_persisted_candidates(root: Path | None = None) -> list[dict[str, Any]]:
    base = (root or Path.cwd()) / "ops/monetization_lab/DAAS-FACTS/candidates"
    return _load_json_objects(base, "candidate")


def select_next_job(
    queue: list[dict[str, Any]],
    state: dict[str, Any],
    *,
    now: datetime | None = None,
    learning_records: list[dict[str, Any]] | tuple[dict[str, Any], ...] | None = None,
) -> dict[str, Any] | None:
    published = state.get("published", {}) if isinstance(state, dict) else {}
    if not isinstance(published, dict):
        raise AutopilotError("state.published must be an object")
    learning = list(learning_records) if learning_records is not None else _load_persisted_learning()
    candidates = list(queue) + _load_persisted_candidates()
    seen_job_ids: set[str] = set()
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    for raw in candidates:
        raw_job_id = str(raw.get("job_id", "")).strip() if isinstance(raw, dict) else ""
        if raw_job_id and raw_job_id in seen_job_ids:
            continue
        if raw_job_id:
            seen_job_ids.add(raw_job_id)
        try:
            job = validate_job(raw)
        except AutopilotError as exc:
            if "MONETIZATION_GATE HOLD" in str(exc) or "monetization_evidence" in str(exc):
                continue
            raise
        if job["job_id"] in published:
            continue
        feedback = should_suppress_candidate(
            job.get("topic", ""), job.get("editorial_angle", ""), learning
        )
        if feedback.suppress:
            continue
        not_before = str(job.get("not_before", "")).strip()
        if not_before:
            due = datetime.fromisoformat(not_before.replace("Z", "+00:00"))
            if current.astimezone(timezone.utc) < due.astimezone(timezone.utc):
                continue
        return job
    return None


def _atomic_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        try:
            os.unlink(temp_name)
        except FileNotFoundError:
            pass


def mark_published(state_path: Path, job_id: str, video_id: str, content_id: str) -> dict[str, Any]:
    try:
        state = json.loads(state_path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        state = {"published": {}}
    if not isinstance(state, dict):
        raise AutopilotError("state must be an object")
    published = state.setdefault("published", {})
    if not isinstance(published, dict):
        raise AutopilotError("state.published must be an object")
    job_id = str(job_id).strip()
    video_id = str(video_id).strip()
    content_id = str(content_id).strip()
    if not job_id or not video_id or not content_id:
        raise AutopilotError("job_id, video_id and content_id are required")
    existing = published.get(job_id)
    record = {"video_id": video_id, "content_id": content_id}
    if existing is not None:
        if existing != record:
            raise AutopilotError("published state collision")
        return existing
    for other_job, other in published.items():
        if isinstance(other, dict) and (
            other.get("video_id") == video_id or other.get("content_id") == content_id
        ):
            raise AutopilotError(f"published state collision with {other_job}")
    published[job_id] = record
    _atomic_write(state_path, state)
    return record

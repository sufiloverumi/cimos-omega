from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from .av_policy_lock import CANONICAL_AV_PROFILE, normalize_av_profile


class CellError(RuntimeError):
    pass


def _atomic_write(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush(); os.fsync(handle.fileno())
        os.replace(temp_name, path)
    finally:
        try: os.unlink(temp_name)
        except FileNotFoundError: pass


def validate_cell_config(raw: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, dict):
        raise CellError("cell config must be an object")
    cfg = dict(raw)
    for key in ("channel_key", "provider", "expected_channel_id", "timezone"):
        if not str(cfg.get(key, "")).strip():
            raise CellError(f"{key} is required")
    try:
        cfg["av_profile"] = normalize_av_profile(cfg.get("av_profile"))
    except ValueError as exc:
        raise CellError(str(exc)) from exc
    if cfg["av_profile"] != CANONICAL_AV_PROFILE:
        raise CellError("non-canonical AV profile is forbidden")
    try: ZoneInfo(str(cfg["timezone"]))
    except ZoneInfoNotFoundError as exc: raise CellError("invalid timezone") from exc
    cadence = cfg.get("cadence_local")
    if not isinstance(cadence, list) or not cadence:
        raise CellError("cadence_local is required")
    for value in cadence:
        try: datetime.strptime(str(value), "%H:%M")
        except ValueError as exc: raise CellError(f"invalid cadence time: {value}") from exc
    quality = cfg.get("quality")
    if not isinstance(quality, dict): raise CellError("quality config is required")
    score = quality.get("min_score")
    if not isinstance(score, (int, float)) or not 0 <= score <= 100:
        raise CellError("quality.min_score must be 0-100")
    if not isinstance(quality.get("required_passes"), list) or not quality["required_passes"]:
        raise CellError("quality.required_passes is required")
    return cfg


def evaluate_quality_score(config: dict[str, Any], evidence: dict[str, Any]) -> dict[str, Any]:
    cfg = validate_cell_config(config); q = cfg["quality"]
    holds: list[str] = []
    if not q["script_words_min"] <= int(evidence.get("word_count", -1)) <= q["script_words_max"]: holds.append("word_count")
    if not q["duration_min"] <= float(evidence.get("duration_seconds", -1)) <= q["duration_max"]: holds.append("duration_seconds")
    if int(evidence.get("scene_count", -1)) != int(q["scene_count"]): holds.append("scene_count")
    if int(evidence.get("source_evidence_count", -1)) < int(q["source_evidence_min"]): holds.append("source_evidence_count")
    if int(evidence.get("hook_words", 999)) > 12: holds.append("hook_words")
    for key in q["required_passes"]:
        expected = "FINAL_AV_QA_PASS" if key == "final_av_qa_status" else "PASS"
        if str(evidence.get(key, "")).upper() != expected: holds.append(key)
    checks = 5 + len(q["required_passes"])
    score = round(100 * (checks - len(set(holds))) / checks)
    return {"score": score, "publish_ready": not holds and score >= q["min_score"], "hold_reasons": sorted(set(holds))}


def classify_failure(message: str) -> str:
    text = str(message).lower()
    if any(x in text for x in ("wrong channel", "identity mismatch", "rejected", "deleted", "copyright", "policy")):
        return "PROVIDER_FATAL"
    if any(x in text for x in ("429", "quota", "timeout", "temporar", "503", "502", "connection")):
        return "PROVIDER_RETRYABLE"
    if any(x in text for x in ("voice_qa", "vnext", "format_qa", "quality", "caption", "audio")):
        return "QUALITY_FATAL"
    return "UNKNOWN_FATAL"


def record_failure(path: Path, job_id: str, message: str, *, attempt: int, max_attempts: int = 3) -> dict[str, Any]:
    try: payload = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError: payload = {"jobs": {}}
    jobs = payload.setdefault("jobs", {})
    category = classify_failure(message)
    retryable = category == "PROVIDER_RETRYABLE"
    state = "RETRY_PENDING" if retryable and attempt < max_attempts else "DEAD_LETTER"
    record = {"attempts": attempt, "max_attempts": max_attempts, "category": category, "state": state, "last_error": str(message), "updated_at": datetime.now(timezone.utc).isoformat()}
    jobs[str(job_id)] = record
    _atomic_write(path, payload)
    return record

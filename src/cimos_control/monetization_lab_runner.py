from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
import os
from pathlib import Path
from typing import Any, Callable

from .monetization_gate import OpportunityEvidence, score_opportunity
from .monetization_lab_state import (
    build_learning_record,
    checkpoint_due_hours,
    persist_checkpoint,
    persist_learning,
)
from .youtube_analytics import AnalyticsAuthRequired, AnalyticsSnapshot, fetch_video_snapshot


@dataclass(frozen=True)
class PublishedItem:
    content_id: str
    video_id: str
    published_at: datetime
    duration_seconds: float
    opportunity_score: float | None
    novelty_score: float | None
    topic: str = ""
    editorial_angle: str = ""


def _read_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return default


def _write_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _measured_hours(path: Path) -> set[int]:
    payload = _read_json(path, {}) or {}
    checkpoints = payload.get("checkpoints") if isinstance(payload, dict) else {}
    if not isinstance(checkpoints, dict):
        return set()
    result: set[int] = set()
    for key in checkpoints:
        try:
            result.add(int(key))
        except (TypeError, ValueError):
            continue
    return result


def closed_loop_evidence_exists(root: Path) -> bool:
    analytics_dir = root / "analytics"
    learning_dir = root / "learning"
    if not analytics_dir.is_dir() or not learning_dir.is_dir():
        return False
    for analytics_path in analytics_dir.glob("*.json"):
        analytics = _read_json(analytics_path, {}) or {}
        if not isinstance(analytics, dict):
            continue
        content_id = str(analytics.get("content_id", "")).strip()
        video_id = str(analytics.get("video_id", "")).strip()
        checkpoints = analytics.get("checkpoints")
        if not content_id or not video_id or not isinstance(checkpoints, dict) or not checkpoints:
            continue
        learning = _read_json(learning_dir / f"{content_id}.json", {}) or {}
        if not isinstance(learning, dict):
            continue
        if (
            str(learning.get("content_id", "")).strip() == content_id
            and str(learning.get("video_id", "")).strip() == video_id
            and learning.get("classification")
            and learning.get("disposition")
        ):
            return True
    return False


def measure_published_item(
    item: PublishedItem,
    *,
    root: Path,
    now: datetime,
    fetcher: Callable[[PublishedItem, int], AnalyticsSnapshot],
) -> dict[str, Any]:
    analytics_path = root / "analytics" / f"{item.content_id}.json"
    learning_path = root / "learning" / f"{item.content_id}.json"
    due = checkpoint_due_hours(
        item.published_at,
        now,
        measured_hours=_measured_hours(analytics_path),
    )
    if not due:
        return {"status": "NO_DUE_CHECKPOINT", "content_id": item.content_id, "video_id": item.video_id}
    checkpoint = due[-1]
    snapshot = fetcher(item, checkpoint)
    if snapshot.video_id != item.video_id or snapshot.age_hours != checkpoint:
        raise ValueError("analytics fetcher returned mismatched identity/checkpoint")
    persist_checkpoint(analytics_path, content_id=item.content_id, snapshot=snapshot)
    learning = build_learning_record(
        content_id=item.content_id,
        snapshot=snapshot,
        duration_seconds=item.duration_seconds,
        opportunity_score=item.opportunity_score,
        novelty_score=item.novelty_score,
        topic=item.topic,
        editorial_angle=item.editorial_angle,
    )
    persist_learning(learning_path, learning)
    return {
        "status": "MEASURED",
        "content_id": item.content_id,
        "video_id": item.video_id,
        "checkpoint_hours": checkpoint,
        "classification": learning["classification"],
        "disposition": learning["disposition"],
    }


def _score_from_job(job: dict[str, Any]) -> tuple[float | None, float | None]:
    raw = job.get("monetization_evidence")
    if not isinstance(raw, dict):
        return None, None
    required = ("demand", "hook", "utility", "novelty", "source_authority", "visual_potential", "channel_fit")
    if any(key not in raw for key in required):
        return None, None
    try:
        decision = score_opportunity(OpportunityEvidence(**{key: raw[key] for key in required}))
        novelty = float(raw["novelty"]) / 100.0
    except (TypeError, ValueError):
        return None, None
    return decision.score, novelty


def _load_candidate_jobs(repo_root: Path) -> dict[str, dict[str, Any]]:
    base = repo_root / "ops/monetization_lab/DAAS-FACTS/candidates"
    jobs: dict[str, dict[str, Any]] = {}
    if not base.is_dir():
        return jobs
    for path in sorted(base.glob("*.json")):
        payload = _read_json(path)
        if not isinstance(payload, dict):
            raise ValueError(f"candidate record must be an object: {path}")
        job_id = str(payload.get("job_id", "")).strip()
        if not job_id:
            raise ValueError(f"candidate record missing job_id: {path}")
        existing = jobs.get(job_id)
        if existing is not None and existing != payload:
            raise ValueError(f"candidate job collision for {job_id}")
        jobs[job_id] = payload
    return jobs


def discover_published_items(repo_root: Path) -> list[PublishedItem]:
    state = _read_json(repo_root / "ops/daas_facts_autopilot_state.json", {}) or {}
    queue_doc = _read_json(repo_root / "ops/daas_facts_autopilot_queue.json", {}) or {}
    queue = queue_doc.get("queue") if isinstance(queue_doc, dict) else []
    jobs: dict[str, dict[str, Any]] = {
        str(job.get("job_id")): job
        for job in queue or []
        if isinstance(job, dict) and job.get("job_id")
    }
    for job_id, candidate in _load_candidate_jobs(repo_root).items():
        existing = jobs.get(job_id)
        if existing is not None and existing != candidate:
            raise ValueError(f"published job provenance collision for {job_id}")
        jobs[job_id] = candidate
    published = state.get("published") if isinstance(state, dict) else {}
    if not isinstance(published, dict):
        raise ValueError("autopilot state published must be an object")
    items: list[PublishedItem] = []
    for job_id, state_record in sorted(published.items()):
        if not isinstance(state_record, dict):
            continue
        content_id = str(state_record.get("content_id", "")).strip()
        video_id = str(state_record.get("video_id", "")).strip()
        if not content_id or not video_id:
            continue
        ledger_path = repo_root / "ops/provider_ledger/DAAS-FACTS" / f"{content_id}.json"
        ledger = _read_json(ledger_path, {}) or {}
        if ledger.get("provider_state") not in {"PROVIDER_VERIFIED", "ALREADY_PROVIDER_VERIFIED"}:
            continue
        if ledger.get("processing_status") != "succeeded" or ledger.get("privacy_status") != "public":
            continue
        if str(ledger.get("video_id", "")).strip() != video_id:
            raise ValueError(f"provider ledger video collision for {content_id}")
        published_at_raw = str((((ledger.get("readback") or {}).get("snippet") or {}).get("publishedAt")) or "").strip()
        if not published_at_raw:
            raise ValueError(f"provider ledger missing publishedAt for {content_id}")
        published_at = datetime.fromisoformat(published_at_raw.replace("Z", "+00:00"))
        job = jobs.get(str(job_id), {})
        opportunity_score, novelty_score = _score_from_job(job)
        items.append(
            PublishedItem(
                content_id=content_id,
                video_id=video_id,
                published_at=published_at,
                duration_seconds=float(job.get("duration_seconds", 55.0)) if isinstance(job, dict) else 55.0,
                opportunity_score=opportunity_score,
                novelty_score=novelty_score,
                topic=str(job.get("topic", "")) if isinstance(job, dict) else "",
                editorial_angle=str(job.get("editorial_angle", "")) if isinstance(job, dict) else "",
            )
        )
    return items


def run_repository_once(repo_root: Path, *, now: datetime | None = None) -> dict[str, Any]:
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    root = repo_root / "ops/monetization_lab/DAAS-FACTS"
    status_path = root / "status.json"
    client_id = os.environ.get("YT_CLIENT_ID", "").strip()
    client_secret = os.environ.get("YT_CLIENT_SECRET", "").strip()
    refresh_token = os.environ.get("YT_REFRESH_TOKEN", "").strip()
    expected_channel = os.environ.get("EXPECTED_CHANNEL_ID", "").strip()
    if not all((client_id, client_secret, refresh_token, expected_channel)):
        status = {
            "state": "CONFIGURATION_BLOCKED",
            "blocker": "missing YouTube OAuth configuration",
            "checked_at": current.isoformat(),
            "closed_loop_verified": closed_loop_evidence_exists(root),
        }
        _write_json(status_path, status)
        return status

    measured: list[dict[str, Any]] = []
    try:
        for item in discover_published_items(repo_root):
            def fetcher(published_item: PublishedItem, checkpoint: int) -> AnalyticsSnapshot:
                return fetch_video_snapshot(
                    client_id=client_id,
                    client_secret=client_secret,
                    refresh_token=refresh_token,
                    expected_channel_id=expected_channel,
                    video_id=published_item.video_id,
                    start_date=published_item.published_at.date().isoformat(),
                    end_date=current.date().isoformat(),
                    age_hours=checkpoint,
                )
            result = measure_published_item(item, root=root, now=current, fetcher=fetcher)
            if result["status"] == "MEASURED":
                measured.append(result)
    except AnalyticsAuthRequired:
        status = {
            "state": "READY_FOR_ANALYTICS_AUTH",
            "blocker": "ANALYTICS_AUTH_REQUIRED",
            "required_scope": "https://www.googleapis.com/auth/yt-analytics.readonly",
            "checked_at": current.isoformat(),
            "measured_count": len(measured),
            "closed_loop_verified": closed_loop_evidence_exists(root),
        }
        _write_json(status_path, status)
        return status

    status = {
        "state": "ACTIVE",
        "checked_at": current.isoformat(),
        "measured_count": len(measured),
        "measurements": measured,
        "closed_loop_verified": closed_loop_evidence_exists(root),
    }
    _write_json(status_path, status)
    return status


def main() -> int:
    repo_root = Path(os.environ.get("GITHUB_WORKSPACE", ".")).resolve()
    status = run_repository_once(repo_root)
    print(json.dumps(status, indent=2, sort_keys=True))
    return 3 if status.get("state") in {"READY_FOR_ANALYTICS_AUTH", "CONFIGURATION_BLOCKED"} else 0


if __name__ == "__main__":
    raise SystemExit(main())

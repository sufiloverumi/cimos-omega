import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from cimos_control.daas_facts_autopilot import (
    AutopilotError,
    mark_published,
    select_next_job,
    validate_job,
)


def _job(job_id: str, script: str | None = None) -> dict:
    words = script or " ".join(["fact"] * 135)
    return {
        "job_id": job_id,
        "channel_key": "DAAS-FACTS",
        "topic": f"topic {job_id}",
        "editorial_angle": f"angle {job_id}",
        "hook": "Why does this happen?",
        "script": words,
        "title": f"Title {job_id}",
        "description": "Evergreen factual short with credited sources.",
        "sources": ["https://www.nasa.gov/", "https://www.noaa.gov/"],
        "beats": [
            {"headline": f"Beat {i}", "body": f"Visual explanation {i}", "caption": f"Caption {i}"}
            for i in range(1, 8)
        ],
    }


def test_select_next_job_skips_published_and_is_stable():
    queue = [_job("A"), _job("B"), _job("C")]
    state = {"published": {"A": {"video_id": "vid-a"}}}
    assert select_next_job(queue, state)["job_id"] == "B"
    assert select_next_job(queue, state)["job_id"] == "B"


def test_select_next_job_respects_not_before():
    a = _job("A")
    a["not_before"] = "2026-09-11T15:00:00-07:00"
    before = datetime(2026, 9, 11, 21, 59, tzinfo=timezone.utc)
    due = datetime(2026, 9, 11, 22, 0, tzinfo=timezone.utc)
    assert select_next_job([a], {"published": {}}, now=before) is None
    assert select_next_job([a], {"published": {}}, now=due)["job_id"] == "A"


def test_validate_job_enforces_vnext_content_contract():
    validated = validate_job(_job("A"))
    assert validated["channel_key"] == "DAAS-FACTS"
    assert 130 <= validated["word_count"] <= 150
    assert len(validated["beats"]) == 7
    assert len(validated["sources"]) >= 2
    assert validated["content_id"].startswith("CIMOS-FACTS-AUTO-")


def test_validate_job_rejects_short_script():
    with pytest.raises(AutopilotError, match="130-150"):
        validate_job(_job("A", "too short"))


def test_validate_job_rejects_wrong_channel():
    job = _job("A")
    job["channel_key"] = "DAAS-BUSINESS"
    with pytest.raises(AutopilotError, match="DAAS-FACTS"):
        validate_job(job)


def test_mark_published_is_idempotent_and_rejects_video_collision(tmp_path: Path):
    state_path = tmp_path / "state.json"
    state_path.write_text(json.dumps({"published": {}}), encoding="utf-8")
    first = mark_published(state_path, "A", "video-1", "CONTENT-1")
    second = mark_published(state_path, "A", "video-1", "CONTENT-1")
    assert first == second
    with pytest.raises(AutopilotError, match="collision"):
        mark_published(state_path, "A", "video-2", "CONTENT-1")

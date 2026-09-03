from datetime import datetime, timezone

import pytest

from cimos_control.job_ledger import (
    JobState,
    RouteState,
    ProductionJob,
    claim_job,
    complete_render,
    create_route_jobs,
)
from cimos_control.render_contract import RenderEvidence


def _evidence() -> RenderEvidence:
    return RenderEvidence(
        width=1080,
        height=1920,
        video_codec="h264",
        audio_codec="aac",
        has_audio=True,
        duration_seconds=60.0,
        file_size=1234,
        output_path="/tmp/P2-001.mp4",
    )


def test_claim_transitions_only_ready_job_and_sets_lease():
    job = ProductionJob.ready(
        content_id="P2-001",
        payload={"voice_url": "https://example.test/v.mp3"},
    )

    claimed = claim_job(job, "lease-1", datetime(2026, 9, 3, tzinfo=timezone.utc))

    assert claimed.state is JobState.RENDERING
    assert claimed.claim_token == "lease-1"
    assert claimed.claimed_at == datetime(2026, 9, 3, tzinfo=timezone.utc)
    assert job.state is JobState.READY_TO_RENDER


def test_claim_rejects_canary_or_non_ready_job():
    canary = ProductionJob.ready(
        content_id="CANARY-001",
        payload={"voice_url": "https://example.test/v.mp3"},
    )
    with pytest.raises(ValueError, match="canary"):
        claim_job(canary, "lease-1", datetime.now(timezone.utc))

    held = ProductionJob.ready(
        content_id="P2-002",
        payload={"voice_url": "https://example.test/v.mp3"},
    ).with_state(JobState.HOLD)
    with pytest.raises(ValueError, match="READY_TO_RENDER"):
        claim_job(held, "lease-2", datetime.now(timezone.utc))


def test_claim_rejects_active_lease():
    claimed = claim_job(
        ProductionJob.ready(
            content_id="P2-003",
            payload={"voice_url": "https://example.test/v.mp3"},
        ),
        "lease-1",
        datetime.now(timezone.utc),
    )

    with pytest.raises(ValueError, match="active lease"):
        claim_job(claimed, "lease-2", datetime.now(timezone.utc))


def test_complete_render_requires_verified_evidence_and_https_r2_url():
    claimed = claim_job(
        ProductionJob.ready(
            content_id="P2-004",
            payload={"voice_url": "https://example.test/v.mp3"},
        ),
        "lease-1",
        datetime.now(timezone.utc),
    )

    completed = complete_render(claimed, _evidence(), "https://assets.example.test/P2-004.mp4")

    assert completed.state is JobState.R2_VERIFIED
    assert completed.r2_url == "https://assets.example.test/P2-004.mp4"
    assert completed.render_evidence == _evidence()

    with pytest.raises(ValueError, match="HTTPS"):
        complete_render(claimed, _evidence(), "http://assets.example.test/P2-004.mp4")


def test_create_route_jobs_returns_three_independent_project2_routes():
    claimed = claim_job(
        ProductionJob.ready(
            content_id="P2-005",
            payload={"voice_url": "https://example.test/v.mp3"},
        ),
        "lease-1",
        datetime.now(timezone.utc),
    )
    completed = complete_render(claimed, _evidence(), "https://assets.example.test/P2-005.mp4")

    routes = create_route_jobs(completed)

    assert {(route.content_id, route.channel) for route in routes} == {
        ("P2-005", "YOUTUBE"),
        ("P2-005", "FACEBOOK"),
        ("P2-005", "TIKTOK"),
    }
    assert all(route.state is RouteState.PENDING for route in routes)
    assert len({route.idempotency_key for route in routes}) == 3

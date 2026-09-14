import json
from pathlib import Path

from cimos_control.monetization_lab_runner import discover_published_items


def test_discovery_reads_monetization_provenance_from_durable_candidate(tmp_path: Path):
    content_id = "CIMOS-FACTS-AUTO-CANDIDATE"
    video_id = "vid-candidate"
    (tmp_path / "ops").mkdir()
    (tmp_path / "ops/daas_facts_autopilot_state.json").write_text(json.dumps({
        "published": {"LAB-CANDIDATE-001": {"content_id": content_id, "video_id": video_id}}
    }), encoding="utf-8")
    (tmp_path / "ops/daas_facts_autopilot_queue.json").write_text(json.dumps({"queue": []}), encoding="utf-8")

    candidate_dir = tmp_path / "ops/monetization_lab/DAAS-FACTS/candidates"
    candidate_dir.mkdir(parents=True)
    (candidate_dir / "candidate.json").write_text(json.dumps({
        "job_id": "LAB-CANDIDATE-001",
        "topic": "Why astronauts float in orbit",
        "editorial_angle": "Explain orbital free fall while gravity remains strong",
        "monetization_evidence": {
            "demand": 88, "hook": 94, "utility": 86, "novelty": 90,
            "source_authority": 98, "visual_potential": 96, "channel_fit": 95
        }
    }), encoding="utf-8")

    ledger_dir = tmp_path / "ops/provider_ledger/DAAS-FACTS"
    ledger_dir.mkdir(parents=True)
    (ledger_dir / f"{content_id}.json").write_text(json.dumps({
        "provider_state": "PROVIDER_VERIFIED",
        "processing_status": "succeeded",
        "privacy_status": "public",
        "video_id": video_id,
        "readback": {"snippet": {"publishedAt": "2026-09-14T17:00:00Z"}}
    }), encoding="utf-8")

    items = discover_published_items(tmp_path)
    assert len(items) == 1
    assert items[0].opportunity_score is not None
    assert items[0].opportunity_score >= 85
    assert items[0].novelty_score == 0.90
    assert items[0].topic == "Why astronauts float in orbit"

import json
from pathlib import Path

from cimos_control.daas_facts_autopilot import select_next_job


def _candidate() -> dict:
    return {
        "job_id": "LAB-CANDIDATE-001",
        "channel_key": "DAAS-FACTS",
        "topic": "Why astronauts float in orbit",
        "editorial_angle": "Explain orbital free fall while gravity remains strong",
        "hook": "Why do astronauts float if gravity is still strong?",
        "script": " ".join(["orbit"] * 135),
        "title": "Why Astronauts Float Even With Gravity",
        "description": "A source-backed explanation of microgravity and orbital free fall.",
        "sources": ["https://www.nasa.gov/learning-resources/for-kids-and-students/what-is-microgravity-grades-5-8/", "https://www.nasa.gov/missions/station/iss-research/station-science-101-research-in-microgravity-higher-faster-longer/"],
        "beats": [{"headline": f"Beat {i}", "body": f"Visual {i}", "caption": f"Caption {i}"} for i in range(1, 8)],
        "monetization_evidence": {
            "demand": 88,
            "hook": 94,
            "utility": 86,
            "novelty": 90,
            "source_authority": 98,
            "visual_potential": 96,
            "channel_fit": 95
        }
    }


def test_selector_loads_scored_candidates_from_monetization_lab(tmp_path: Path, monkeypatch):
    candidate_dir = tmp_path / "ops/monetization_lab/DAAS-FACTS/candidates"
    candidate_dir.mkdir(parents=True)
    (candidate_dir / "candidate.json").write_text(json.dumps(_candidate()), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    selected = select_next_job([], {"published": {}})
    assert selected is not None
    assert selected["job_id"] == "LAB-CANDIDATE-001"
    assert selected["monetization_decision"] == "PRODUCE"
    assert selected["monetization_score"] >= 85

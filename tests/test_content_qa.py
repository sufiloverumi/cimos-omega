import copy
import json
from pathlib import Path

from cimos_control import content_qa as cq
from cimos_control import job_spec

JOBS = Path("omega-one/recovery-2026-11-27/jobs")
V1 = json.loads((JOBS / "FAC-20261128-001.json").read_text())
V2 = json.loads((JOBS / "FAC-20261128-001.v2.PROPOSED.json").read_text())


def test_pilot_v1_findings_are_reported():
    r = cq.lint(V1)
    assert r["status"] == "WARN" and r["metrics"]["word_count"] == 144
    assert any(w.startswith("VISUALS_UNRELATED") for w in r["warnings"])
    assert "NO_PRIMARY_OR_PEER_REVIEWED_SOURCE" in r["warnings"] and "FEW_TAGS=2" in r["warnings"]


def test_pilot_v2_proposal_fixes_sourcing_and_tags_and_stays_a_valid_job():
    r = cq.lint(V2)
    assert "NO_PRIMARY_OR_PEER_REVIEWED_SOURCE" not in r["warnings"] and not any(w.startswith("FEW_TAGS") for w in r["warnings"])
    assert 130 <= r["metrics"]["word_count"] <= 150 and r["metrics"]["longest_sentence_words"] <= 16
    assert job_spec.validate_job(V2, job_spec.cr.load_registry(job_spec.REGISTRY)) == []


def test_hard_failures():
    j = copy.deepcopy(V1); j["sources"] = j["sources"][:1]; j["ai_disclosure"] = None; j["script"] = "Too short."
    r = cq.lint(j)
    assert r["status"] == "FAIL" and {f.split("=")[0].split(" ")[0] for f in r["fails"]} >= {"WORD_COUNT", "SOURCES", "AI_DISCLOSURE_NOT_SET"}


def test_unhedged_absolutes_flagged_but_hedged_ones_pass():
    j = copy.deepcopy(V1); j["title"] = "Honey never spoils and is guaranteed safe"
    assert cq.lint(j)["metrics"]["unhedged_absolutes"]
    j["title"] = "Why honey almost never spoils"
    assert cq.lint(j)["metrics"]["unhedged_absolutes"] == []


def test_related_visuals_are_recognised():
    j = copy.deepcopy(V1)
    for s in j["scenes"]:
        s["visual_intent"] = s["text"]
    assert cq.lint(j)["metrics"]["scenes_with_related_visual"] == "7/7"

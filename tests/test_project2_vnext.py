import pytest

from cimos_control.project2_vnext import build_project2_vnext_plan


def _job(script_words=144):
    return {
        "content_id": "VN-004-AUTO",
        "qa_approved": True,
        "quality_standard": "CIMOS-QUALITY-VNEXT-1.0",
        "title": "SBA Size Standards 2026 — Verify Before You Bid",
        "hook": "A proposed SBA rule could change eligibility, but verify the final rule before acting.",
        "script": " ".join(f"word{i}" for i in range(script_words)),
    }


def test_vnext_plan_has_fourteen_distinct_scenes_and_dynamic_captions():
    plan = build_project2_vnext_plan(_job())
    assert len(plan["scenes"]) == 14
    assert len(set(plan["scenes"])) == 14
    assert len(plan["captions"]) >= 18
    assert all(1 <= len(chunk.split()) <= 4 for chunk in plan["captions"])


def test_vnext_plan_rejects_non_approved_or_wrong_quality_jobs():
    job = _job()
    job["qa_approved"] = False
    with pytest.raises(ValueError, match="qa_approved"):
        build_project2_vnext_plan(job)

    job = _job()
    job["quality_standard"] = "legacy"
    with pytest.raises(ValueError, match="CIMOS-QUALITY-VNEXT-1.0"):
        build_project2_vnext_plan(job)


def test_vnext_plan_preserves_locked_script_word_range():
    with pytest.raises(ValueError, match="130-150"):
        build_project2_vnext_plan(_job(120))

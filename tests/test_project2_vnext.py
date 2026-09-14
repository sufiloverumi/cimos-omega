import pytest

from cimos_control.project2_vnext import (
    build_project2_vnext_plan,
    select_certifiable_project2_job,
    wrap_caption_safe,
)


def _job(script_words=144, content_id="VN-004-AUTO"):
    return {
        "content_id": content_id,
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


def test_wrap_caption_safe_keeps_long_four_word_caption_inside_two_32_char_lines():
    lines = wrap_caption_safe("small-business eligibility if adopted.", width=32, max_lines=2)
    assert 1 <= len(lines) <= 2
    assert all(len(line) <= 32 for line in lines)
    assert " ".join(lines).replace("  ", " ") == "small-business eligibility if adopted."


def test_wrap_caption_safe_rejects_single_token_wider_than_safe_zone():
    with pytest.raises(ValueError, match="safe zone"):
        wrap_caption_safe("x" * 33, width=32, max_lines=2)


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


def test_selector_skips_invalid_legacy_job_and_selects_valid_vnext_job():
    legacy = _job(170, content_id="VN-002-E2E")
    valid = _job(144, content_id="VN-004-AUTO")
    selected = select_certifiable_project2_job([legacy, valid], final_pass_ids=set())
    assert selected["content_id"] == "VN-004-AUTO"


def test_selector_skips_already_certified_job():
    valid = _job(144, content_id="VN-004-AUTO")
    assert select_certifiable_project2_job([valid], final_pass_ids={"VN-004-AUTO"}) is None

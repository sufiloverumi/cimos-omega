"""Techniques adopted selectively from AgriciDaniel/claude-youtube (MIT, commit 84c3fa6): see
omega-one/research/CLAUDE_YOUTUBE_SKILL_REVIEW_2026-12-04.md. Only deterministic, checkable rules are adopted."""
import json
from pathlib import Path

from cimos_control import channel_dashboard as cd
from cimos_control import growth as g
from cimos_control import packaging_score as ps


def test_channel_greeting_openers_are_blocked():
    for opener in ("Hey guys, here is why honey never spoils.", "Welcome back to DAAS Facts.", "In this video we explain cap rates.",
                   "Today we're going to talk about FDIC limits."):
        assert any(w.startswith("HOOK_CHANNEL_GREETING") for w in g.lint_job({"title": "Honey Never Spoils: The 3,000-Year Jar", "script": opener + " More."}))
    assert not any(w.startswith("HOOK_CHANNEL_GREETING") for w in g.lint_job({"title": "x", "script": "Honey from a 3,000-year-old tomb was still edible. Why?"}))


def test_ending_type_looks_past_the_required_follow_line():
    loop = "Honey can sit in a sealed jar for three thousand years. Low water starves bacteria. That is why the jar of honey lasts years. Follow DAAS Facts for food science."
    assert g.ending_type(loop) == "loop"
    assert g.ending_type("Rates rose. The bank pays less than inflation. Follow DAAS Finance for rate math.") == "payoff"
    assert g.ending_type("Rates rose. Would you move your savings? Follow DAAS Finance.") == "question"
    assert g.features("t", loop, "DAAS-FACTS")["ending"] == "loop"


def test_shorts_visible_title_and_description_preview_are_advice_not_gates():
    job = {"seo": {"primary_query": "fdic insurance limit"}, "script": "fifty thousand", "description": "x " * 80 + "FDIC insurance limit.",
           "title": "Why Your Savings Might Not Be Safe: The FDIC Insurance Limit"}
    r = ps.score_title(job["title"], job)
    assert "KEYWORD_AFTER_FIRST_40_CHARS" in r["flags"] and not r["blocking"]
    assert "DESC_KEYWORD_NOT_IN_FIRST_125_CHARS" in ps.check_description(job)
    front = ps.score_title("FDIC Insurance Limit: Why $50,000 Isn't Covered", {**job, "script": "fifty thousand dollars"})
    assert front["components"]["keyword"] == 20


def test_retention_curve_shapes_are_labelled():
    def curve(rows):
        return {"status": "OK", "columns": ["elapsedVideoTimeRatio", "audienceWatchRatio"], "rows": rows}
    assert cd.drop_off(curve([[0.0, 1.0], [0.1, 0.45], [0.25, 0.4], [0.5, 0.35], [0.9, 0.3]]))["diagnosis"].startswith("HOOK_CLIFF")
    assert cd.drop_off(curve([[0.0, 1.0], [0.25, 0.85], [0.45, 0.8], [0.55, 0.6], [0.9, 0.5]]))["diagnosis"].startswith("MID_VALLEY")
    assert cd.drop_off(curve([[0.0, 1.2], [0.25, 1.1], [0.5, 1.05], [0.9, 1.02]]))["diagnosis"].startswith("LOOPING")
    assert cd.drop_off(curve([[0.0, 1.0], [0.25, 0.9], [0.5, 0.8], [0.9, 0.7]]))["diagnosis"].startswith("STEADY")


def test_existing_batches_still_pass_the_tightened_lint():
    for b in ("batch-30-2026-12-02", "batch-31-2026-12-04"):
        jobs = [json.loads(p.read_text()) for p in sorted(Path(f"omega-one/{b}/jobs").glob("*.json"))]
        assert not any(w.startswith("HOOK_CHANNEL_GREETING") for j in jobs for w in g.lint_job(j))

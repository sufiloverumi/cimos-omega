import json
import subprocess
import sys

from cimos_control import growth as g


def test_hook_and_title_classification():
    assert g.hook_type("Why is the ocean salty? Because rivers.") == "question"
    assert g.hook_type("Closing one card can push utilization to eighty. More.") == "number"
    assert g.hook_type("Keep it all at one bank and fifty thousand can be uninsured.") == "stakes"
    assert g.hook_type("The yellow was there all summer, hidden under the green. Then.") == "contrast"
    assert g.hook_type("Leaves hold pigments. More.") == "statement"
    assert g.title_style("Sinking funds") == "bare_label" and g.title_style("Why ice floats #shorts") == "bare_label"
    assert g.title_style("$4.80 vs. $6: Which Grocery Pack Is Cheaper per Ounce?") == "question"
    assert g.title_style("FDIC Insurance: Why $50,000 of This $300,000 Isn't Covered") == "number"
    assert g.title_style("Autumn Leaves Were Yellow All Summer. Here's Why") == "payoff"


def test_lint_flags_the_batch_24_template_and_passes_a_specific_package():
    bad = {"content_id": "X1", "title": "Sinking funds", "script": "Why do bills surprise you? Because. Follow DAAS Facts for more."}
    w = g.lint_job(bad)
    assert any(x.startswith("TITLE_BARE_LABEL") for x in w) and any(x.startswith("HOOK_GENERIC_QUESTION") for x in w)
    assert any(x.startswith("CTA_GENERIC") for x in w)
    good = {"content_id": "X2", "title": "Closing a Credit Card Can Push Utilization From 30% to 80%",
            "script": "Closing one credit card can push your utilization from thirty percent to eighty. Here is the math."}
    assert g.lint_job(good) == []
    res = g.lint_batch([bad, dict(bad, content_id="X3"), good])
    assert any(x.startswith("HOOK_TYPE_MONOCULTURE question 2/3") for x in res["batch"])
    assert any(x.startswith("TITLE_STYLE_MONOCULTURE bare_label") for x in res["batch"])


def _rec(views24, title="Sinking funds", ch="DAAS-FACTS"):
    return {"channel_key": ch, "title": title, "published": "2026-12-01T00:00:00+00:00",
            "milestones": {"24": {"views": views24, "likes": 0, "at": "2026-12-02T01:00:00Z"}}, "samples": [{"views": views24}]}


def test_learn_needs_min_n_on_both_sides_and_a_clear_gap():
    videos = {f"b{i}": _rec(2) for i in range(5)}
    videos.update({f"s{i}": _rec(12, "Rivers Carry 4 Billion Tons of Salt to the Sea") for i in range(4)})
    f = g.learn(g.rows({"videos": videos}, {"items": {}}, {}))
    assert f["24"]["title_style"]["verdict"]["status"] == "INSUFFICIENT_DATA"            # only 4 in the second arm
    videos["s4"] = _rec(12, "Rivers Carry 4 Billion Tons of Salt to the Sea")
    f = g.learn(g.rows({"videos": videos}, {"items": {}}, {}))
    v = f["24"]["title_style"]["verdict"]
    assert v == {"status": "WINNER", "arm": "number", "median": 12, "next_best_median": 2}
    assert any("title_style=number won at 24 h" in x for x in g.guidance(f))
    videos.update({f"c{i}": _rec(3, "Rivers Carry 4 Billion Tons of Salt to the Sea") for i in range(6)})
    f = g.learn(g.rows({"videos": videos}, {"items": {}}, {}))
    assert f["24"]["title_style"]["verdict"]["status"] == "NO_CLEAR_DIFFERENCE"         # median 3 vs 2


def test_rows_join_publish_ledger_and_jobs_and_unknown_stays_unknown():
    a = {"videos": {"rUEICVTcAGA": {"channel_key": "DAAS-FINANCE", "title": "Expense ratios over time", "published": "2026-12-03T17:04:00+00:00",
                                    "samples": [{"views": 0}]}}}
    p = {"items": {"k": {"content_id": "FIN-1", "youtube_video_id": "rUEICVTcAGA"}}}
    r = g.rows(a, p, {"FIN-1": {"script": "Why do fees matter? Because."}})[0]
    assert r["omega"] and r["features"]["hook_type"] == "question" and r["views"] == {"24": None, "72": None, "168": None}
    assert "| UNKNOWN | UNKNOWN | UNKNOWN | 0 |" in g.report_md([r], g.learn([r]), "now")


def test_cli_report_and_lint(tmp_path):
    (tmp_path / "a.json").write_text(json.dumps({"videos": {"v": _rec(3)}}))
    (tmp_path / "p.json").write_text(json.dumps({"items": {}}))
    jd = tmp_path / "jobs"; jd.mkdir()
    (jd / "x.json").write_text(json.dumps({"content_id": "X", "title": "Sinking funds", "script": "Why? Because."}))
    env = {"PYTHONPATH": "src"}
    out = subprocess.run([sys.executable, "-m", "cimos_control.growth", "report", "--analytics", str(tmp_path / "a.json"), "--publish",
                          str(tmp_path / "p.json"), "--jobs", str(jd / "*.json"), "--out-md", str(tmp_path / "r.md"),
                          "--out-json", str(tmp_path / "r.json")], env=env, capture_output=True, text=True)
    assert out.returncode == 0 and "growth report" in (tmp_path / "r.md").read_text() and json.loads((tmp_path / "r.json").read_text())["schema"] == 1
    assert subprocess.run([sys.executable, "-m", "cimos_control.growth", "lint", str(jd)], env=env, capture_output=True).returncode == 1


def test_plan_batch_exploits_winner_in_half_and_explores_the_rest():
    none = g.plan_batch({})
    assert none["hook_type"]["winner"] is None and none["hook_type"]["min_count"] == {} and len(none["hook_type"]["slots"]) == 4
    f = {"72": {"hook_type": {"verdict": {"status": "WINNER", "arm": "stakes"}}}, "24": {"hook_type": {"verdict": {"status": "WINNER", "arm": "number"}}}}
    p = g.plan_batch(f)
    assert p["hook_type"]["winner"] == "stakes" and p["hook_type"]["slots"][:2] == ["stakes", "stakes"] and p["hook_type"]["min_count"] == {"stakes": 2}
    jobs = [{"channel_key": "DAAS-TECH", "title": "T", "script": "Your card can cost you more. X."},
            {"channel_key": "DAAS-TECH", "title": "T", "script": "Fifty percent of it. X."}]
    assert g.check_plan(jobs, p) == ["PLAN_MISMATCH DAAS-TECH hook_type=stakes 1/2"]
    jobs[1]["script"] = "A scam can cost you. X."
    assert g.check_plan(jobs, p) == []


def _r(ch, day, fmt, v):
    return {"channel": ch, "published": f"2026-12-{day:02d}T10:00:00+00:00", "features": {"format": fmt}, "views": {"72": v}}


def test_compare_paired_sign_test_needs_pairs_on_same_channel_and_day():
    rs = [_r("DAAS-FACTS", d, "short_30_45", 9) for d in range(1, 11)] + [_r("DAAS-FACTS", d, "standard", 3) for d in range(1, 11)]
    out = g.compare_paired(rs, "72")
    assert out["pairs"] == 10 and out["short_30_45_wins"] == 10 and out["status"] == "WINNER short_30_45" and out["p_value"] < 0.01
    few = g.compare_paired(rs[:5] + rs[10:15], "72")
    assert few["status"] == "INSUFFICIENT_DATA"
    mixed = [_r("DAAS-TECH", d, "short_30_45", 5 + (d % 2) * 2) for d in range(1, 13)] + [_r("DAAS-TECH", d, "standard", 6) for d in range(1, 13)]
    assert g.compare_paired(mixed, "72")["status"] == "NO_CLEAR_DIFFERENCE"
    unpaired = [_r("DAAS-TECH", 1, "short_30_45", 9), _r("DAAS-LUXURY", 1, "standard", 1)]
    assert g.compare_paired(unpaired, "72")["pairs"] == 0


def test_youtube_analytics_adds_retention_per_arm_and_unknown_without_it():
    a = {"videos": {f"v{i}": _rec(5, "Sinking funds") for i in range(3)}}
    yt = {"channels": {"DAAS-FACTS": {"status": "OK", "videos": {"v0": {"averageViewPercentage": 70.0, "subscribersGained": 1},
                                                                  "v1": {"averageViewPercentage": 50.0}}},
                       "DAAS-TECH": {"status": "NOT_AUTHORIZED"}}}
    rs = g.rows(a, {"items": {}}, {}, yt)
    assert [r["retention_pct"] for r in rs] == [70.0, 50.0, None] and rs[0]["subscribers_gained"] == 1
    f = g.learn(rs)
    assert f["retention_pct"]["title_style"]["arms"]["bare_label"] == {"n": 2, "median": 60.0}
    assert "UNKNOWN until the owner" in g.report_md(g.rows(a, {"items": {}}, {}), g.learn(g.rows(a, {"items": {}}, {})), "now")


def test_job_index_includes_experiment_jobs():
    idx = g.job_index()
    assert "FAC-20261203-101" in idx and idx["FAC-20261203-101"]["format"] == "short_30_45" and "FAC-20261202-001" in idx


def test_follow_reason_must_name_a_theme_t22():
    assert g.cta_is_vague("A rule. Follow The Money Systems for clear money rules.")
    assert g.cta_is_vague("A rule. Follow DAAS Luxury for more.")
    assert not g.cta_is_vague("A rule. Follow DAAS Business for payroll deadlines that keep you compliant.")
    assert not g.cta_is_vague("A rule. Follow DAAS Facts for winter science.")
    assert not g.cta_is_vague("No follow line here.") and not g.cta_is_vague("")
    job = {"title": "Overdraft Fees: The Opt-In Rule Banks Must Follow", "script": "Banks need your opt-in. Follow The Money Systems for clear money rules."}
    assert any(w.startswith("CTA_VAGUE") for w in g.lint_job(job))
    assert any(w.startswith("CTA_VAGUE") for w in g.lint_job({**job, "content_id": "MON-20261215-001"}))
    assert not any(w.startswith("CTA_VAGUE") for w in g.lint_job({**job, "content_id": "MON-20261212-006"}))


def test_paired_comparison_uses_the_pacific_day_not_utc():
    """2026-12-15: 8 E4 Shorts had 24 h data but 0 pairs, because an 18:00 PT slot carries the next UTC date."""
    row = lambda fmt, pub, v: {"channel": "DAAS-TECH", "published": pub, "features": {"format": fmt}, "views": {"24": v}}
    rs = [row("standard", "2026-12-11T14:02:00+00:00", 4), row("short_30_45", "2026-12-12T02:02:00+00:00", 9)]
    out = g.compare_paired(rs, "24")
    assert out["pairs"] == 1 and out["short_30_45_wins"] == 1 and out["status"] == "INSUFFICIENT_DATA"


def test_report_shows_paired_results_so_channel_mix_cannot_pass_as_a_winner():
    md = g.report_md([], {}, "now")
    assert "E6 music bed**, 72 h: 0 pairs" in md and "INSUFFICIENT_DATA" in md


def test_pooled_winner_never_becomes_guidance_for_a_randomized_experiment():
    """2026-12-16: pooled data named short_30_45 the winner with one valid pair; only compare_paired may decide E4 and E6."""
    won = lambda arm: {"arms": {}, "verdict": {"status": "WINNER", "arm": arm, "median": 20, "next_best_median": 10}}
    f = {"72": {"format": won("short_30_45"), "length": won("<110w"), "music": won("music"), "ending": won("question")}, "24": {}, "168": {}}
    out = g.guidance(f)
    assert any("ending=question won" in x for x in out)
    assert not any(x.startswith(("format=", "length=", "music=")) for x in out)

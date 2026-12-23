import json
from datetime import UTC, datetime

import pytest

from cimos_control import buffer_publish as bp
from cimos_control import growth as g
from cimos_control import ops_report as rep
from cimos_control import packaging_score as ps
from cimos_control import publish_ledger as pl
from cimos_control import title_style as ts


@pytest.mark.parametrize("title,key,emoji", [
    ("How Much Can You Gift in 2026? $19,000", "DAAS-FINANCE", "💰"), ("Tech Support Pop-Up Scam: Never Call the Number", "DAAS-TECH", "⚠️"),
    ("Mortgage Rate Lock Explained: 30, 45 or 60 Days", "MONEY-SYSTEMS", "🏠"), ("Kobe Beef Isn't a Breed", "DAAS-LUXURY", "🥩")])
def test_one_fitting_emoji_at_the_end(title, key, emoji):
    t = ts.styled_title(title, key)
    assert t == f"{title} {emoji}" and ts.styled_title(t, key) == t
    assert len(ps.EMOJI.findall(t)) == 1 and ts.plain(t) == title


def test_every_channel_has_a_default_and_the_limit_holds():
    for key in ps.NICHE:
        assert ts.pick("Zzz", key) in ts.DEFAULTS[key]
    assert len(ts.styled_title("x" * 100, "DAAS-FACTS")) == 100
    assert ts.styled_description("Body.", "Zzz", "DAAS-FACTS").endswith(" Body.") and ts.styled_description("", "Zzz", "DAAS-FACTS") == ""


def test_public_title_with_emoji_still_confirms_the_post():
    due = "2026-12-13T14:00:00.000Z"
    it = {"content_id": "TEC-1", "channel_key": "DAAS-TECH", "due_at": due, "state": pl.SUBMITTED, "provider_post_id": "p", "media_sha256": "s"}
    feed = {"videos": {"v1aaaaaaaaa": {"channel_key": "DAAS-TECH", "title": "Router Reset ⚠️", "published": "2026-12-13T14:03:00+00:00"}}}
    released = {"TEC-1": {"title": "Router Reset"}}
    assert rep.already_public([it], released, {"items": {}}, feed) == {"TEC-1": "v1aaaaaaaaa"}
    led = {"items": {"DAAS-TECH::TEC-1": it}}
    assert bp.confirm_from_public_feed(led, feed, {"TEC-1": "Router Reset"}, datetime(2026, 12, 14, 9, tzinfo=UTC))["confirmed"] == ["DAAS-TECH::TEC-1"]


def test_new_scripts_must_have_a_hook_in_title_and_description():
    job = {"content_id": "LUX-20261224-001", "title": "Why Real Panettone Must Use Butter", "description": "Real panettone uses butter."}
    assert [p.split()[0] for p in ts.rule_problems(job)] == ["TITLE_NO_VIRAL_HOOK", "DESC_NO_VIRAL_HOOK"]
    assert "TITLE_NO_VIRAL_HOOK" in " ".join(g.lint_job({**job, "script": "Butter."}))
    assert ts.rule_problems({**job, "content_id": "LUX-20261223-001"}) == []
    assert ts.rule_problems({**job, "title": "Panettone Law: 16% Butter or It Isn't Real", "description": "At least 16 percent butter."}) == []


def test_an_untrue_number_still_blocks():
    job = {"title": "Save $5 Million in 7 Days", "script": "Save a little each week.", "description": "", "seo": {}}
    assert ps.score_title(job["title"], job)["blocking"]


def test_lint_cli_fails_a_new_batch_without_a_hook(tmp_path):
    job = {"content_id": "LUX-20261224-001", "channel_key": "DAAS-LUXURY", "title": "Why Real Panettone Must Use Butter",
           "description": "Real panettone uses butter.", "script": "Real panettone uses butter by law."}
    (tmp_path / "LUX-20261224-001.json").write_text(json.dumps(job))
    assert g.main(["lint", str(tmp_path)]) == 1


@pytest.mark.parametrize("title,frame", [
    ("HSA Limits 2027: $4,500 Alone vs $9,000 for Family", "contrast"), ("Never Delete Photos Before an iPhone Trade-In", "stakes"),
    ("The Real Reason a Ball Drops on New Year's Eve", "curiosity"), ("Klarna to Pay $16 Million Over Buyer Protection", "number"),
    ("Panettone Labels", "none")])
def test_title_frames(title, frame):
    assert ts.title_frame(title) == frame
    assert g.features(title, None, "DAAS-TECH")["title_frame"] == frame


def test_late_hooks_and_invented_first_person_stories_fail_new_scripts():
    job = {"content_id": "FIN-20261224-001", "description": "The limit is $7,500."}
    names = lambda t: [p.split()[0] for p in ts.rule_problems({**job, "title": t})]
    assert names("Retirement Account Contribution Rules: $7,500") == ["TITLE_NO_VIRAL_HOOK_EARLY"]
    for t in ("How I Saved $10,000 in 30 Days", "I Tried 7 Budgets", "My $200K Mistake"):
        assert names(t) == ["TITLE_FAKE_FIRST_PERSON"]
    for t in ("Series I Bonds: 1 Rule", "World War I Ended at 11 A.M.", "Your IRA Limit Is $7,500", "Stop: Never Call the Number on a Pop-Up"):
        assert names(t) == []

import io
import json
import subprocess
import sys
from pathlib import Path

import yaml

from cimos_control import community as cm
from cimos_control import engagement as en

ROOT = Path(__file__).resolve().parents[1]
SRC = [{"url": "https://www.aip.org/x", "title": "AIP Inside Science: Solstice", "supports": "water holds about four times more heat than air"}]


def post(**kw):
    p = {"post_id": "FAC-P-T-01", "type": "image", "day": "2026-12-07", "time_local": "11:00",
         "text": "The shortest day is not the coldest.\n\nWater holds about 4 times more heat than air.", "hashtags": ["#DAASFacts"],
         "image": {"headline": "Why the cold comes later", "visual": {"kind": "bars", "items": [["Water", 4], ["Air", 1]], "highlight": 0}},
         "sources": SRC}
    p.update(kw)
    return p


def test_post_gates_youtube_limits_figures_and_language():
    assert cm.lint_post(post(), "DAAS-FACTS") == []
    assert "FIGURE_UNVERIFIED 7" in cm.lint_post(post(text="Water holds about 7 times more heat than air."), "DAAS-FACTS")
    assert "SOURCES_REQUIRED" in cm.lint_post(post(sources=[]), "DAAS-FACTS")
    poll = post(type="poll", text="Pick our next Short.", poll={"options": ["A" * 66, "B"]}, sources=[])
    assert "POLL_2_TO_4_OPTIONS_MAX_65" in cm.lint_post(poll, "DAAS-FACTS")
    quiz = post(type="quiz", text="Which is right?", quiz={"options": ["About 99%", "About 4 times"], "correct": 1, "explanation": "Water holds about 4 times more heat."})
    assert cm.lint_post(quiz, "DAAS-FACTS") == []                     # the wrong answer (99%) is a distractor, not a claim
    quiz["quiz"]["correct"] = 5
    assert "QUIZ_EXACTLY_ONE_CORRECT" in cm.lint_post(quiz, "DAAS-FACTS")
    assert any(x.startswith("ENGAGEMENT_BAIT") for x in cm.lint_post(post(text="Comment YES if you knew! Water holds about 4 times more heat."), "DAAS-FACTS"))
    assert "TIER_C_DISCLAIMER_MISSING (\"Education only.\")" in cm.lint_post(post(), "MONEY-SYSTEMS")
    assert cm.lint_post(post(type="promo", video_id="short", text="Watch this."), "DAAS-FACTS") == ["PROMO_NEEDS_PUBLISHED_VIDEO_ID"]


def test_pack_gates_mix_variety_and_one_post_a_day():
    posts = [post(post_id=f"P{i}", day=f"2026-12-0{i + 1}", text=f"Fact {i}: water holds about 4 times more heat than air.") for i in range(7)]
    res = cm.lint_pack({"channel_key": "DAAS-FACTS", "posts": posts})
    assert "MIX_NEEDS_1_QUIZ" in res["batch"] and "MIX_NEEDS_1_POLL" in res["batch"]
    posts[1]["day"] = posts[0]["day"]
    assert any("MORE_THAN_ONE_POST_A_DAY" in x for x in cm.lint_pack({"channel_key": "DAAS-FACTS", "posts": posts})["batch"])


def test_week1_pilot_packs_pass_and_render(tmp_path):
    ev = json.loads((ROOT / "omega-one/policy/editorial_evidence.json").read_text())
    for ch in ("DAAS-FACTS", "MONEY-SYSTEMS"):
        pk = json.loads((ROOT / f"omega-one/community/2026-W50/{ch}/pack.json").read_text())
        assert cm.lint_pack(pk, ev)["problems"] == 0, ch
        assert len(pk["posts"]) == 7 and pk["status"] == "PREPARED_NOT_SCHEDULED"
    out = cm.render_image("DAAS-FACTS", {"kind": "number", "value": "≈ 3.5%", "label": "salt"}, "Seawater is salty", tmp_path / "x.png", footer="Source: NOAA")
    from PIL import Image
    assert Image.open(out).size == (1080, 1080)
    from cimos_control import scene_diagrams as sd
    assert (sd.TOP, sd.BOTTOM) == (170, 1020)                         # video layout restored after a post render


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def thread(cid, text, author="UCviewer"):
    return {"snippet": {"videoId": "vid1", "totalReplyCount": 0, "topLevelComment": {"id": cid, "snippet": {
        "videoId": "vid1", "textOriginal": text, "publishedAt": "2026-12-03T10:00:00Z", "likeCount": 1, "authorChannelId": {"value": author}}}}}


def test_monitor_uses_api_key_only_isolates_channels_and_never_leaks_the_key():
    reg = {"channels": [{"channel_key": "DAAS-FACTS", "youtube_channel_id": "UCfacts"}, {"channel_key": "MONEY-SYSTEMS", "youtube_channel_id": "UCmoney"},
                        {"channel_key": "DAAS-TECH", "youtube_channel_id": "UCtech"}]}
    def op(url, timeout=30):
        assert "key=SECRETKEY" in url and "allThreadsRelatedToChannelId" in url and "access_token" not in url
        if "UCmoney" in url:
            raise RuntimeError("HTTP 403 for key SECRETKEY")
        return Resp(json.dumps({"items": [thread("c1", "Can you make a video on escrow?"), thread("c2", "Join my crypto mentor t.me/x"),
                                          thread("c3", "Thanks!", author="UCfacts")]}).encode())
    inbox = en.monitor(reg, ["DAAS-FACTS", "MONEY-SYSTEMS"], "SECRETKEY", {}, "now", opener=op)
    assert set(inbox["comments"]) == {"c1", "c2", "c3"} and "DAAS-TECH" not in inbox["status"]
    assert inbox["comments"]["c1"]["class"] == "request" and inbox["comments"]["c2"]["class"] == "spam" and inbox["comments"]["c3"]["own"]
    assert inbox["status"]["MONEY-SYSTEMS"].startswith("ERROR") and "SECRETKEY" not in json.dumps(inbox)
    assert en.monitor(reg, ["DAAS-FACTS"], "", {}, "now")["status"]["DAAS-FACTS"].startswith("NOT_CONFIGURED")


def test_reply_drafts_are_gated_and_capped():
    inbox = {"comments": {
        "q": {"channel_key": "MONEY-SYSTEMS", "class": "question", "state": "NEW", "own": False},
        "s": {"channel_key": "DAAS-FACTS", "class": "spam", "state": "NEW", "own": False},
        "o": {"channel_key": "DAAS-FACTS", "class": "praise", "state": "NEW", "own": True}}}
    good = {"comment_id": "q", "text": "Good question: under Regulation X a small shortage can be repaid within 30 days or spread over 12 months. Education only."}
    assert en.lint_draft(good, inbox, []) == []
    assert "FINANCE_ADVICE" in en.lint_draft({"comment_id": "q", "text": "You should buy index funds now."}, inbox, [])
    assert "LINK_NOT_OURS_OR_CITED_SOURCE" in en.lint_draft({"comment_id": "q", "text": "See https://example.com/deal"}, inbox, [])
    assert "PERSONA_OR_AI_DISCLAIMER_WORDING" in en.lint_draft({"comment_id": "q", "text": "As an AI, I think so."}, inbox, [])
    assert any(x.startswith("NO_AUTOMATED_REPLY_FOR_SPAM") for x in en.lint_draft({"comment_id": "s", "text": "Thanks!"}, inbox, []))
    assert "NEVER_REPLY_TO_OWN_COMMENT" in en.lint_draft({"comment_id": "o", "text": "Thanks!"}, inbox, [])
    assert "REPEATS_RECENT_REPLY" in en.lint_draft(good, inbox, [good["text"]])
    res = en.lint_drafts({"drafts": [good, dict(good)]}, inbox)
    assert "DUPLICATE_DRAFT_FOR_COMMENT" in res["drafts"]["q"] and res["mode"].startswith("DRAFT_ONLY")


def test_no_comment_write_path_exists_and_secrets_are_split_per_job():
    wf = yaml.safe_load((ROOT / ".github/workflows/omega-analytics.yml").read_text())
    collect, comments = wf["jobs"]["collect"]["env"], wf["jobs"]["comments"]["env"]
    assert "YOUTUBE_API_KEY" not in collect and not any(k.startswith("YT_") for k in comments)
    src = (ROOT / "src/cimos_control/engagement.py").read_text()
    assert "comments.insert" not in src.replace("comments.insert`", "") or "NOT implemented" in src
    assert "force-ssl" not in json.dumps(wf)


def test_public_comments_expire_after_30_days_unless_refreshed():
    from cimos_control import engagement as eg
    inbox = {"comments": {"old": {"first_seen": "2026-11-01T00:00:00Z", "last_refreshed": "2026-11-05T00:00:00Z"},
                          "fresh": {"first_seen": "2026-11-01T00:00:00Z", "last_refreshed": "2026-12-06T00:00:00Z"},
                          "legacy": {"first_seen": "2026-12-01T00:00:00Z"}}}
    assert eg.expire(inbox, "2026-12-07T00:00:00Z") == 1
    assert set(inbox["comments"]) == {"fresh", "legacy"} and inbox["expired_under_policy"] == 1

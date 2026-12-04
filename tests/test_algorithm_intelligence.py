"""Directive 2026-12-04 (Algorithm Intelligence & Monetization Optimization): music bed, packaging score, dashboard."""
import io
import json
import subprocess
import wave
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
import pytest

from cimos_control import analytics_collect as ac
from cimos_control import channel_dashboard as cd
from cimos_control import growth as g
from cimos_control import music_bed as mb
from cimos_control import packaging_score as ps


# ------------------------------------------------------------------ music bed (E6)
def test_every_channel_has_an_original_deterministic_bed_that_varies_by_video():
    for key in mb.MOODS:
        a, pa = mb.synthesize(key, 8, "X-1")
        b, _ = mb.synthesize(key, 8, "X-1")
        c, _ = mb.synthesize(key, 8, "X-2")
        assert a.shape == (8 * mb.SR, 2) and np.array_equal(a, b)
        assert float(np.max(np.abs(a))) <= 10 ** (-6 / 20) + 1e-6           # headroom: peak -6 dBFS
        assert "original" in pa["rights"] and pa["generator"] == mb.GENERATOR
        assert not (a.shape == c.shape and np.allclose(a, c))               # a new content id gives a different bed
    with pytest.raises(ValueError):
        mb.synthesize("SIGNAL-FILES", 5)


def test_arm_split_is_stable_about_half_and_overridable():
    pol = {"enabled": True, "music_share": 0.5}
    arms = [mb.arm_for({"content_id": f"FAC-20261205-{i:03d}", "channel_key": "DAAS-FACTS"}, pol) for i in range(400)]
    assert 0.4 < arms.count("music") / len(arms) < 0.6
    assert arms == [mb.arm_for({"content_id": f"FAC-20261205-{i:03d}", "channel_key": "DAAS-FACTS"}, pol) for i in range(400)]
    job = {"content_id": "FAC-20261205-001", "channel_key": "DAAS-FACTS"}
    assert mb.arm_for(job, {"enabled": False}) == "none"
    assert mb.arm_for({**job, "audio": {"music": True}}, {"enabled": False}) == "music"
    assert mb.arm_for({**job, "audio": {"music": False}}, pol) == "none"
    assert json.loads(Path("omega-one/policy/music_policy.json").read_text())["experiment"] == "E6"


def _voice(path: Path, seconds=12.0, sr=24000):
    t = np.arange(int(sr * seconds)) / sr
    syl = (0.5 + 0.5 * np.sin(2 * np.pi * 4.5 * t)) ** 2 * ((t % 4.0) < 3.4)
    v = (np.random.default_rng(3).standard_normal(len(t)) * 0.2 + np.sin(2 * np.pi * 140 * t) * 0.2) * syl
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((v / np.abs(v).max() * 0.7 * 32767).astype("<i2").tobytes())


def test_mix_ducks_the_bed_far_under_the_voice_and_fails_closed(tmp_path):
    _voice(tmp_path / "v.wav")
    ev = mb.mix(tmp_path / "v.wav", "DAAS-FINANCE", tmp_path / "m.wav", seed="FIN-1", work=tmp_path / "w")
    assert ev["status"] == "MUSIC_MIXED" and ev["voice_over_bed_lu"] >= mb.MIN_VOICE_OVER_BED_LU
    assert (tmp_path / "m.wav").is_file() and len(ev["bed_sha256"]) == 64
    loud = mb.mix(tmp_path / "v.wav", "DAAS-FINANCE", tmp_path / "loud.wav", seed="FIN-1", work=tmp_path / "w2", gain_db=12.0)
    assert loud["status"] == "MUSIC_DROPPED_BED_TOO_LOUD" and not (tmp_path / "loud.wav").exists()


# ------------------------------------------------------------------ packaging score
JOB = {"content_id": "MON-1", "channel_key": "MONEY-SYSTEMS", "seo": {"primary_query": "fdic insurance limit"},
       "script": "Keep three hundred thousand dollars at one bank, and fifty thousand of it can be uninsured.",
       "description": "FDIC insurance limit explained with one example. Sources: FDIC.", "hashtags": ["#FDIC", "#Banking"]}


def test_numbers_in_titles_must_be_spoken_and_power_words_supported():
    ok = ps.score_title("FDIC Insurance: Why $50,000 of This $300,000 Isn't Covered", JOB)
    assert ok["blocking"] == [] and ok["score"] >= 70
    bad = ps.score_title("FDIC Insurance: Why $75,000 Isn't Covered", JOB)
    assert any(f.startswith("NUMBER_NOT_IN_SCRIPT") for f in bad["blocking"])
    sec = ps.score_title("The Secret FDIC Rule Banks Hide", JOB)
    assert any(f.startswith("POWER_WORD_UNSUPPORTED secret") for f in sec["blocking"])
    assert "MISLEADING_RISK" in ps.score_title("SHOCKING FDIC Rule You Won't Believe!!", JOB)["blocking"]
    assert any(f.startswith("EXCESSIVE_CAPS") for f in ps.score_title("SHOCKING FDIC Rule", JOB)["flags"])
    assert "BARE_LABEL" in ps.score_title("FDIC insurance", JOB)["flags"]
    assert {80.0, 85.0, 250000.0, 4e9} <= ps.spoken_numbers("eighty-five percent, eighty, two hundred fifty thousand dollars, four billion tons")


def test_best_candidate_and_engagement_bait_reach_the_batch_lint():
    job = {**JOB, "title": "FDIC insurance", "title_candidates": ["FDIC Insurance: Why $50,000 of This $300,000 Isn't Covered"]}
    assert ps.best_title(job)["title"].startswith("FDIC Insurance: Why")
    w = g.lint_job(job)
    assert any(x.startswith("PKG_TITLE_NOT_BEST_CANDIDATE") for x in w)
    title = "FDIC Insurance: Why $50,000 of This $300,000 Isn't Covered"
    bait = {**JOB, "title": title, "description": JOB["description"] + " Subscribe and comment to win a $50 gift card!"}
    assert any(w.startswith("PKG_ENGAGEMENT_BAIT") for w in g.lint_job(bait))
    generic = {**JOB, "title": title, "description": JOB["description"] + " Like and subscribe!"}   # allowed by YouTube: advice only
    assert not any("ENGAGEMENT" in w for w in g.lint_job(generic))
    assert any(w.startswith("CTA_GENERIC_ENGAGEMENT") for w in ps.check_description(generic))


def test_current_batch_31_has_no_blocking_packaging_flags():
    jobs = [json.loads(p.read_text()) for p in sorted(Path("omega-one/batch-31-2026-12-04/jobs").glob("*.json"))]
    assert jobs and all(not ps.check_job(j)["blocking"] for j in jobs)


# ------------------------------------------------------------------ growth: E6 arm comes from what was rendered
def test_growth_rows_take_the_rendered_music_arm_from_the_production_ledger():
    analytics = {"videos": {"v1": {"channel_key": "DAAS-FACTS", "title": "t", "published": "2026-12-05T00:00:00Z", "samples": [{"views": 3}]},
                            "v0": {"channel_key": "DAAS-FACTS", "title": "t", "published": "2026-12-01T00:00:00Z", "samples": [{"views": 3}]}}}
    publish = {"items": {"a": {"youtube_video_id": "v1", "content_id": "FAC-1"}, "b": {"youtube_video_id": "v0", "content_id": "FAC-0"}}}
    produced = {"FAC-1": {"music": {"arm": "music"}}, "FAC-0": {}}
    rs = {r["video_id"]: r for r in g.rows(analytics, publish, {}, None, produced)}
    assert rs["v1"]["features"]["music"] == "music" and "music" not in rs["v0"]["features"]


# ------------------------------------------------------------------ dashboard + YPP tracker
NOW = datetime(2026, 12, 4, 20, 0, tzinfo=UTC)
PUB = {"items": {f"i{n}": {"channel_key": "DAAS-FACTS", "state": "CONFIRMED", "youtube_video_id": f"v{n}", "due_at": "2026-12-03T09:00:00Z"} for n in range(4)}}


def test_dashboard_reports_unknown_not_zero_without_analytics():
    d = cd.build(PUB, {"videos": {}}, None, NOW)
    facts = next(r for r in d["channels"] if r["channel"] == "DAAS-FACTS")
    assert facts["verified_uploads_90d"] == 4 and facts["subscribers"] is None and facts["expanded_ypp_pct"] is None
    assert facts["realized_revenue_usd"] is None and facts["engaged_views_90d"] is None
    assert "UNKNOWN" in cd.report_md(d, None)


def test_dashboard_gaps_use_engaged_views_never_public_feed_views():
    yt = {"channels": {"DAAS-FACTS": {"status": "OK", "videos": {},
          "channel_totals": {"status": "OK", "values": {"subscriberCount": 120}},
          "window_90d": {"status": "OK", "values": {"views": 9000, "subscribersGained": 30, "subscribersLost": 4, "estimatedMinutesWatched": 600}},
          "engaged_90d": {"status": "OK", "values": {"engagedViews": 6000}},
          "retention_curves": {"v1": {"status": "OK", "columns": ["elapsedVideoTimeRatio", "audienceWatchRatio"],
                                      "rows": [[0.01, 1.0], [0.05, 0.7], [0.25, 0.5], [0.5, 0.4], [0.9, 0.3]]}}}}}
    feed = {"videos": {"v1": {"channel_key": "DAAS-FACTS", "samples": [{"views": 9_999_999}]}}}
    d = cd.build(PUB, feed, yt, NOW)
    r = next(x for x in d["channels"] if x["channel"] == "DAAS-FACTS")
    assert r["expanded_ypp_gap"] == {"subs": 380, "uploads": 0, "shorts_views": 2_994_000}
    assert r["expanded_ypp_pct"] == 0.2 and r["net_subscribers_90d"] == 26 and r["subscriber_conversion_pct"] == 0.333
    assert r["public_feed_views_latest15"] == 9_999_999          # shown, but never used for the gap
    dd = cd.drop_off(yt["channels"]["DAAS-FACTS"]["retention_curves"]["v1"])
    assert dd["at_5pct"] == 0.7 and dd["steepest_drop_at"] == 0.05
    assert "Steepest drop" in cd.report_md(d, yt)


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def test_collector_extras_are_isolated_per_extra():
    def op(req, timeout=30):
        url = req.full_url
        if "oauth2" in url:
            return Resp(b'{"access_token":"AT"}')
        if "part=statistics" in url:
            return Resp(json.dumps({"items": [{"id": "UCf", "statistics": {"subscriberCount": "42", "viewCount": "900", "videoCount": "60"}}]}).encode())
        if "/channels?" in url:
            return Resp(json.dumps({"items": [{"id": "UCf"}]}).encode())
        if "engagedViews" in url:
            raise ValueError("Unknown identifier (engagedViews)")
        if "elapsedVideoTimeRatio" in url:
            return Resp(json.dumps({"columnHeaders": [{"name": "elapsedVideoTimeRatio"}, {"name": "audienceWatchRatio"}, {"name": "relativeRetentionPerformance"}],
                                    "rows": [[0.01, 1.0, 0.5], [0.5, 0.4, 0.5]]}).encode())
        if "subscribersLost" in url:
            return Resp(json.dumps({"columnHeaders": [{"name": "views"}, {"name": "subscribersLost"}], "rows": [[100, 1]]}).encode())
        return Resp(json.dumps({"columnHeaders": [{"name": "video"}, {"name": "views"}], "rows": [["vid1", 40]]}).encode())
    env = {"YT_ANALYTICS_CLIENT_ID": "c", "YT_ANALYTICS_CLIENT_SECRET": "s", "YT_ANALYTICS_REFRESH_DAAS_FACTS": "tok"}
    out = ac.collect({"channels": [{"channel_key": "DAAS-FACTS", "youtube_channel_id": "UCf"}]}, env, NOW, opener=op)["channels"]["DAAS-FACTS"]
    assert out["status"] == "OK" and out["videos"] == {"vid1": {"views": 40}}
    assert out["channel_totals"]["values"]["subscriberCount"] == 42
    assert out["window_90d"]["values"] == {"views": 100, "subscribersLost": 1}
    assert out["engaged_90d"]["status"] == "ERROR"                  # an unsupported metric does not hide the rest
    assert out["retention_curves"]["vid1"]["rows"][1] == [0.5, 0.4, 0.5]
    assert "tok" not in json.dumps(out)

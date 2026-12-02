from datetime import datetime, timedelta, timezone

from cimos_control import public_metrics as pm

FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns:yt="http://www.youtube.com/xml/schemas/2015" xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
 <entry><yt:videoId>R__60-CeeeI</yt:videoId><title>Do You Need an LLC?</title><published>2026-12-02T18:00:05+00:00</published>
  <media:group><media:community><media:starRating count="{likes}" average="5.00" min="1" max="5"/>
  <media:statistics views="{views}"/></media:community></media:group></entry>
 <entry><yt:videoId>old123</yt:videoId><title>Older</title><published>2026-09-01T00:00:00+00:00</published>
  <media:group><media:community><media:statistics views="9"/></media:community></media:group></entry>
</feed>"""
REG = {"channels": [{"channel_key": "DAAS-BUSINESS", "youtube_channel_id": "UCRL1MlHlx1OfecFS914N7hQ"},
                    {"channel_key": "DAAS-TECH", "youtube_channel_id": "UCUameOFTqAg_kS7bfxrRvVg"},
                    {"channel_key": "NOID", "youtube_channel_id": None}]}
PUB = {"items": {"x": {"content_id": "BIZ-20261120-001", "youtube_video_id": "R__60-CeeeI"}}}
T0 = datetime(2026, 12, 2, 18, 0, tzinfo=timezone.utc)


def fetcher(views, likes=1):
    def f(url):
        if "UCUameOFTqAg" in url:
            raise OSError("HTTP 500")          # one channel failing must not block the others
        assert "UCRL1MlHlx1OfecFS914N7hQ" in url
        return FEED.format(views=views, likes=likes)
    return f


def test_parse_feed_reads_views_likes_and_ids():
    e = pm.parse_feed(FEED.format(views=120, likes=7))
    assert e[0] == {"video_id": "R__60-CeeeI", "title": "Do You Need an LLC?", "published": "2026-12-02T18:00:05+00:00",
                    "views": 120, "likes": 7}
    assert e[1]["views"] == 9 and e[1]["likes"] is None


def test_collect_accumulates_snapshots_links_content_ids_and_isolates_failures():
    a = pm.collect({}, REG, PUB, T0 + timedelta(hours=3), fetch=fetcher(10))
    a = pm.collect(a, REG, PUB, T0 + timedelta(hours=25), fetch=fetcher(140))
    rec = a["videos"]["R__60-CeeeI"]
    assert rec["content_id"] == "BIZ-20261120-001" and [s["views"] for s in rec["samples"]] == [10, 140]
    assert a["channels"]["DAAS-BUSINESS"]["feed_videos"] == 2
    assert a["channels"]["DAAS-TECH"]["last_error"].startswith("OSError")
    assert "NOID" not in a["channels"]


def test_views_at_window_uses_first_sample_after_the_age_and_never_estimates():
    a = pm.collect({}, REG, PUB, T0 + timedelta(hours=3), fetch=fetcher(10))
    rec = a["videos"]["R__60-CeeeI"]
    assert pm.views_at(rec, 24) is None                       # not yet 24 h old: UNKNOWN, not extrapolated
    a = pm.collect(a, REG, PUB, T0 + timedelta(hours=25), fetch=fetcher(140))
    assert pm.views_at(a["videos"]["R__60-CeeeI"], 24) == 140
    s = pm.summary(a)["DAAS-BUSINESS"]
    assert s["omega_videos"] == 1 and s["videos"] == 2
    assert s["median_views"]["24"] == 140                     # the September video was never seen near 24 h: UNKNOWN


def test_samples_are_bounded_and_report_marks_unknowns():
    a = {}
    for i in range(pm.MAX_SAMPLES + 5):
        a = pm.collect(a, REG, PUB, T0 + timedelta(hours=i), fetch=fetcher(i))
    assert len(a["videos"]["R__60-CeeeI"]["samples"]) == pm.MAX_SAMPLES
    r = pm.report(a)
    tech = next(line for line in r.splitlines() if line.startswith("| DAAS-TECH"))
    assert "OSError" in tech and "| 0 |" in tech
    biz = next(line for line in r.splitlines() if line.startswith("| DAAS-BUSINESS"))
    assert "| ok |" in biz
    assert "old123" not in r                                  # first seen months after publication: no milestone


def test_milestones_survive_sample_trimming():
    a = {}
    for i in range(0, 200, 2):                                   # about 8 days of samples every 2 h
        a = pm.collect(a, REG, PUB, T0 + timedelta(hours=i), fetch=fetcher(i * 10))
    rec = a["videos"]["R__60-CeeeI"]
    assert len(rec["samples"]) == pm.MAX_SAMPLES
    assert {h: m["views"] for h, m in rec["milestones"].items()} == {"24": 260, "72": 740, "168": 1700}
    assert pm.views_at(rec, 24) == 260 and pm.top(a, 168)[0]["content_id"] == "BIZ-20261120-001"


def test_videos_first_seen_long_after_a_milestone_get_no_milestone():
    a = pm.collect({}, REG, PUB, T0 + timedelta(hours=100), fetch=fetcher(500))
    rec = a["videos"]["R__60-CeeeI"]
    assert rec.get("milestones", {}) == {} and pm.views_at(rec, 24) is None and pm.views_at(rec, 72) is None
    a = pm.collect(a, REG, PUB, T0 + timedelta(hours=170), fetch=fetcher(900))
    assert pm.views_at(a["videos"]["R__60-CeeeI"], 168) == 900          # observed 2 h after 7 d: recorded


def test_collect_repairs_milestones_recorded_too_late():
    a = pm.collect({}, REG, PUB, T0 + timedelta(hours=3), fetch=fetcher(10))
    a["videos"]["old123"]["milestones"] = {"24": {"views": 9, "likes": None, "at": "2026-12-02T21:00:00Z"}}
    a = pm.collect(a, REG, PUB, T0 + timedelta(hours=4), fetch=fetcher(11))
    assert a["videos"]["old123"]["milestones"] == {}

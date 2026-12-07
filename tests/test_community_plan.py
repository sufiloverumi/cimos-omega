import json

from cimos_control import community as cm
from cimos_control import community_plan as cp

PUB = {"items": {f"i{k}": {"channel_key": "DAAS-FACTS", "state": "CONFIRMED", "youtube_video_id": f"vid{k}abcdefg", "content_id": f"X{k}",
                          "title": f"Fact {'abcde'[k - 1]}", "due_at": f"2026-12-0{k}T09:00:00Z"} for k in range(1, 6)}}


def test_plan_starts_at_two_per_day_in_waking_hours_with_varied_types():
    p = cp.plan("2026-W51", PUB, None, {"posts_per_day": {c: 2 for c in cp.CHANNELS}})
    for ch, c in p["channels"].items():
        assert c["posts_per_day"] == 2 and len(c["slots"]) == 14 and c["frequency_decision"].startswith("HOLD")
        assert all(7 <= int(s["time_local"][:2]) <= 21 for s in c["slots"])
        types = [s["type"] for s in c["slots"]]
        assert all(types[i] != types[i + 1] for i in range(len(types) - 1))          # no back-to-back repeats
        assert {"poll", "quiz", "image"} <= set(types)
    assert [s["day"] for s in p["channels"]["DAAS-FACTS"]["slots"]][::2][0] == "2026-12-14"


def test_promos_only_link_verified_publications_and_pass_the_post_gates():
    p = cp.plan("2026-W51", PUB, None, {"posts_per_day": {c: 2 for c in cp.CHANNELS}})
    promos = p["channels"]["DAAS-FACTS"]["auto_promos"]
    assert promos and all(len(x["video_id"]) == 11 and not cm.lint_post(x, "DAAS-FACTS") for x in promos)
    assert [x["video_id"] for x in promos] == ["vid5abcdefg", "vid4abcdefg", "vid3abcdefg"]                # newest first
    assert not p["channels"]["DAAS-TECH"]["auto_promos"]                             # nothing published: no promo invented
    assert all(s["type"] != "promo" for s in p["channels"]["DAAS-TECH"]["slots"])


def test_frequency_moves_only_on_measured_engagement():
    up = [{"posts": 14, "engagement": [5, 4, 6, 3, 8, 5, 4, 5, 6, 3, 4, 5, 6, 7], "net_subscribers": 3}]
    assert cp.next_frequency(2, up)[0] == 3
    assert cp.next_frequency(4, up)[0] == 4                                          # capped
    assert cp.next_frequency(2, [])[1].startswith("HOLD (no recorded")              # unknown is not zero
    zero = [{"posts": 14, "engagement": [0] * 14}, {"posts": 14, "engagement": [0] * 14}]
    assert cp.next_frequency(2, zero)[0] == 1 and cp.next_frequency(1, zero)[0] == 1
    falling = [{"posts": 14, "engagement": [10] * 14}, {"posts": 14, "engagement": [5] * 14, "net_subscribers": 1}]
    assert cp.next_frequency(2, falling)[0] == 2                                     # engagement fell > 20 %: hold
    lost = [{"posts": 14, "engagement": [5] * 14, "net_subscribers": -2}]
    assert cp.next_frequency(2, lost)[0] == 2


def test_post_day_effect_is_labelled_correlation_and_needs_enough_days():
    rows = [[f"2026-12-{d:02d}", 10 + d, 1, 1 if d % 2 else 0, 0, 2, 1, 0] for d in range(1, 15)]
    daily = {"status": "OK", "columns": ["day", "views", "estimatedMinutesWatched", "subscribersGained", "subscribersLost", "likes", "comments", "shares"], "rows": rows}
    e = cp.post_day_effect(daily, {f"2026-12-{d:02d}" for d in range(1, 15, 2)})
    assert e["status"] == "CORRELATION_ONLY" and e["post_days"]["days"] == 7 and e["post_days"]["subscribers_gained"] == 1
    assert cp.post_day_effect({"status": "ERROR"}, set())["status"] == "UNKNOWN"
    assert cp.post_day_effect(daily, {"2026-12-01"})["status"] == "INSUFFICIENT_DATA"


def test_policy_file_starts_every_channel_at_one():
    pol = json.load(open("omega-one/policy/community_policy.json"))
    assert set(pol["posts_per_day"]) == set(cp.CHANNELS) and set(pol["posts_per_day"].values()) == {1}  # owner 2026-12-07: start at 1

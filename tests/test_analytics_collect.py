import io
import json
import urllib.error
from datetime import UTC, datetime

from cimos_control import analytics_collect as ac

REG = {"channels": [{"channel_key": "DAAS-FACTS", "youtube_channel_id": "UCfacts"}, {"channel_key": "DAAS-TECH", "youtube_channel_id": "UCtech"},
                    {"channel_key": "MONEY-SYSTEMS", "youtube_channel_id": "UCmoney"}]}
NOW = datetime(2026, 12, 3, 22, 0, tzinfo=UTC)


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def opener_for(channel_id, seen):
    def op(req, timeout=30):
        url = req.full_url; seen.append(url)
        if "oauth2" in url:
            body = req.data.decode()
            if "refresh_token=bad" in body:
                raise urllib.error.HTTPError(url, 400, "Bad Request", {}, io.BytesIO(b'{"error":"invalid_grant"}'))
            return Resp(b'{"access_token":"AT"}')
        if "/channels?" in url:
            return Resp(json.dumps({"items": [{"id": channel_id}]}).encode())
        if "dimensions=video&" not in url and "dimensions=video" != url[-16:]:   # dashboard / drop-off extras (tested separately)
            return Resp(b'{"columnHeaders": [], "rows": []}')
        assert "startDate=2026-10-29" in url and "endDate=2026-12-03" in url and "averageViewPercentage" in url
        return Resp(json.dumps({"columnHeaders": [{"name": n} for n in ["video", "views", "averageViewPercentage", "subscribersGained"]],
                                "rows": [["vid1", 40, 61.5, 2], ["vid2", 3, 20.0, 0]]}).encode())
    return op


def test_channels_are_isolated_and_secrets_never_leak():
    env = {"YT_ANALYTICS_CLIENT_ID": "cid", "YT_ANALYTICS_CLIENT_SECRET": "csecret", "YT_ANALYTICS_REFRESH_DAAS_FACTS": "good-token"}
    seen = []
    out = ac.collect(REG, env, NOW, opener=opener_for("UCfacts", seen))
    ch = out["channels"]
    assert ch["DAAS-FACTS"]["status"] == "OK" and ch["DAAS-FACTS"]["videos"]["vid1"] == {"views": 40, "averageViewPercentage": 61.5, "subscribersGained": 2}
    assert ch["DAAS-TECH"] == {"status": "NOT_AUTHORIZED", "secret": "YT_ANALYTICS_REFRESH_DAAS_TECH"}
    assert ch["MONEY-SYSTEMS"]["secret"] == "YT_ANALYTICS_REFRESH_MONEY_SYSTEMS"
    dumped = json.dumps(out)
    assert "good-token" not in dumped and "csecret" not in dumped and "AT" not in dumped.replace("AUTHORIZED", "").replace("STATUS", "")


def test_wrong_channel_and_expired_token_are_reported_not_read():
    env = {"YT_ANALYTICS_CLIENT_ID": "c", "YT_ANALYTICS_CLIENT_SECRET": "s", "YT_ANALYTICS_REFRESH_DAAS_FACTS": "good", "YT_ANALYTICS_REFRESH_DAAS_TECH": "bad"}
    seen = []
    out = ac.collect(REG, env, NOW, opener=opener_for("UCsomeoneelse", seen))
    assert out["channels"]["DAAS-FACTS"]["status"] == "WRONG_CHANNEL"
    assert out["channels"]["DAAS-TECH"]["status"] == "TOKEN_NOT_A_REFRESH_TOKEN_FOR_THIS_CLIENT" and out["channels"]["DAAS-TECH"]["fix"]
    assert not any("youtubeanalytics" in u for u in seen)          # no report is read for a mismatched channel

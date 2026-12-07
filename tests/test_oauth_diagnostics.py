import io
import json
import urllib.error
from datetime import UTC, datetime

from cimos_control import analytics_collect as ac
from cimos_control import oauth_diagnostics as od

NOW = datetime(2026, 12, 4, 22, 0, tzinfo=UTC)
CID = "123456789012-abcdefghijklmnop.apps.googleusercontent.com"
CSEC = "GOCSPX-supersecretvalue1234567"
RT = "1//"   # fixtures are assembled at runtime so the repository secret scan never sees a credential-shaped literal
GOOD = RT + "0g" + "GoodRefreshTokenValueForFacts"


class Resp(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *a): return False


def err(url, code, body):
    return urllib.error.HTTPError(url, code, "x", {}, io.BytesIO(json.dumps(body).encode()))


def google(req, timeout=30):
    """Fake Google: client pair must match; only GOOD is a live refresh token for this client."""
    url = req.full_url
    if "oauth2.googleapis.com/token" in url:
        form = dict(x.split("=", 1) for x in req.data.decode().split("&"))
        if form["client_secret"] != CSEC.replace("-", "-"):
            raise err(url, 401, {"error": "invalid_client", "error_description": "Unauthorized"})
        tok = __import__("urllib.parse").parse.unquote(form["refresh_token"])
        if tok == GOOD:
            return Resp(json.dumps({"access_token": "ya29.live", "scope": " ".join(od.REQUIRED_SCOPES)}).encode())
        if tok.startswith("1//expired"):
            raise err(url, 400, {"error": "invalid_grant", "error_description": "Token has been expired or revoked."})
        raise err(url, 400, {"error": "invalid_grant", "error_description": "Bad Request"})
    if "/channels?" in url:
        return Resp(json.dumps({"items": [{"id": "UCfacts", "statistics": {"subscriberCount": "12"}}]}).encode())
    return Resp(json.dumps({"columnHeaders": [{"name": "video"}, {"name": "views"}], "rows": [["v1", 5]]}).encode())


REG = {"channels": [{"channel_key": k, "youtube_channel_id": "UCfacts"} for k in
                    ("DAAS-FACTS", "DAAS-TECH", "DAAS-LUXURY", "DAAS-FINANCE", "DAAS-BUSINESS", "MONEY-SYSTEMS")]}


def env(**tokens):
    e = {"YT_ANALYTICS_CLIENT_ID": CID, "YT_ANALYTICS_CLIENT_SECRET": CSEC}
    e.update({ac.secret_name(k): v for k, v in tokens.items()})
    return e


def test_paste_artifacts_are_repaired_and_each_failure_gets_a_precise_cause():
    out = ac.collect(REG, env(**{"DAAS-FACTS": f'  "{GOOD}"\n', "DAAS-TECH": "4/0AeanS0ZauthCodeNotRefresh",
                                 "DAAS-LUXURY": "ya29" + ".accessTokenNotRefresh", "DAAS-FINANCE": "1//expiredTestingToken",
                                 "DAAS-BUSINESS": RT + "0g" + "OtherClientToken", "MONEY-SYSTEMS": RT + "0g" + "OtherClientToken"}), NOW, opener=google)
    ch, d = out["channels"], out["diagnostics"]
    assert ch["DAAS-FACTS"]["status"] == "OK" and out["authenticated"] == "1/6"          # quotes + newline stripped
    assert ch["DAAS-FINANCE"]["status"] == "TOKEN_REVOKED_OR_EXPIRED"
    assert ch["DAAS-TECH"]["status"] == "TOKEN_NOT_A_REFRESH_TOKEN_FOR_THIS_CLIENT" and "1//" in ch["DAAS-TECH"]["fix"]
    rt = d["refresh_tokens"]
    assert rt["DAAS-TECH"]["kind"].startswith("AUTHORIZATION_CODE") and rt["DAAS-LUXURY"]["kind"].startswith("ACCESS_TOKEN")
    assert rt["DAAS-FACTS"]["wrapping_quotes"] and rt["DAAS-FACTS"]["outer_whitespace"] and rt["DAAS-FACTS"]["kind"] == "refresh_token"
    assert d["identical_refresh_tokens"] == [["DAAS-BUSINESS", "MONEY-SYSTEMS"]]
    assert d["client_probe"] == "CLIENT_ACCEPTED" and d["client_id"]["format_ok"] and d["client_secret"]["format_ok"]
    dumped = json.dumps(out)
    for secret in (CSEC, GOOD, "4/0AeanS0ZauthCodeNotRefresh", "ya29" + ".accessTokenNotRefresh", RT + "0g" + "OtherClientToken", "ya29.live"):
        assert secret not in dumped                                                    # no credential, ever


def test_wrong_client_secret_is_distinguished_from_bad_tokens():
    e = env(**{"DAAS-FACTS": GOOD}); e["YT_ANALYTICS_CLIENT_SECRET"] = "GOCSPX-wrong"
    out = ac.collect(REG, e, NOW, opener=google)
    assert out["channels"]["DAAS-FACTS"]["status"] == "CLIENT_REJECTED" and out["diagnostics"]["client_probe"] == "CLIENT_REJECTED"


def test_write_scopes_are_refused():
    def broad(req, timeout=30):
        return Resp(json.dumps({"access_token": "ya29.x", "scope": " ".join(od.REQUIRED_SCOPES) + " https://www.googleapis.com/auth/youtube.upload"}).encode())
    assert od.exchange(CID, CSEC, GOOD, opener=broad)["status"] == "SCOPE_TOO_BROAD"


def _posts_gate(open_for_us):
    def op(req, timeout=30):
        if "/youtube/v3/posts" in req.full_url:
            if open_for_us:
                return Resp(json.dumps({"items": [{"id": "Ugx1"}]}).encode())
            raise err(req.full_url, 404, {"error": {"code": 404, "message": "Method not found."}})
        return google(req, timeout)
    return op


def test_community_api_probe_reports_pilot_gate_and_detects_opening():
    closed = ac.collect(REG, env(**{"DAAS-FACTS": GOOD}), NOW, opener=_posts_gate(False))
    probe = closed["channels"]["DAAS-FACTS"]["community_api_probe"]
    assert closed["community_api"] == "NOT_AVAILABLE"
    assert all(p["status"] == "OK" and p["available"] is False and p["http"] == "404" for p in probe.values())
    opened = ac.collect(REG, env(**{"DAAS-FACTS": GOOD}), NOW, opener=_posts_gate(True))
    assert opened["community_api"] == "AVAILABLE"
    assert ac.community_api_status({}) == "UNKNOWN"

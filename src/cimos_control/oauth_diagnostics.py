"""Credential diagnostics for the read-only YouTube Analytics collector. It never reveals a credential.

For each secret it reports only shape facts: kind (by Google's documented prefixes), length, and whether whitespace,
quotes or line breaks surround or sit inside the value. It also reports which channels share an identical refresh
token, by channel name only (no value and no hash). Then it classifies Google's token-endpoint answers precisely:

  invalid_client                                   -> CLIENT_REJECTED      (client id/secret pair wrong or deleted)
  unauthorized_client                              -> TOKEN_FOREIGN_CLIENT (token issued to another OAuth client)
  invalid_grant "Token has been expired or revoked" -> TOKEN_REVOKED_OR_EXPIRED (Testing-mode 7-day expiry, user revoked,
                                                       or the 100-token-per-client limit pushed it out)
  invalid_grant "Bad Request"                      -> TOKEN_NOT_A_REFRESH_TOKEN_FOR_THIS_CLIENT (malformed, an auth
                                                       code or access token pasted instead, or minted by another client)

A one-time probe with a deliberately invalid refresh token proves whether the client id/secret pair is accepted
(Google answers invalid_grant for a valid client and invalid_client otherwise) without using any real token.

Safe auto-repair: surrounding whitespace, quotes and line breaks are stripped before use (a common paste artifact).
"""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Callable

TOKEN_URL = "https://oauth2.googleapis.com/token"
REQUIRED_SCOPES = ("https://www.googleapis.com/auth/yt-analytics.readonly", "https://www.googleapis.com/auth/youtube.readonly")
WRITE_SCOPES = {"https://www.googleapis.com/auth/youtube", "https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/youtube.force-ssl", "https://www.googleapis.com/auth/youtubepartner"}   # refused


def clean(value: str | None) -> str:
    """Strip whitespace, line breaks and one pair of wrapping quotes (paste artifacts). Never alters the inner value."""
    v = (value or "").strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'`":
        v = v[1:-1].strip()
    return v


def kind_of_refresh(v: str) -> str:
    if not v:
        return "MISSING"
    if v.startswith("1//"):
        return "refresh_token"
    if v.startswith("4/"):
        return "AUTHORIZATION_CODE (single-use code from Step 1, not the refresh token from Step 2)"
    if v.startswith("ya29."):
        return "ACCESS_TOKEN (expires in 1 hour; the refresh token is the other field)"
    if v.startswith("{"):
        return "JSON_BLOB (paste only the refresh_token value)"
    if v.startswith("GOCSPX-") or v.endswith(".apps.googleusercontent.com"):
        return "CLIENT_CREDENTIAL (client id/secret pasted into a refresh-token secret)"
    return "UNRECOGNIZED"


def shape(raw: str | None) -> dict:
    raw = raw or ""
    return {"length": len(raw), "cleaned_length": len(clean(raw)), "outer_whitespace": raw != raw.strip(),
            "wrapping_quotes": clean(raw) != raw.strip(), "inner_whitespace": bool(re.search(r"\s", clean(raw)))}


def credential_report(env: dict, secret_names: dict[str, str]) -> dict:
    cid, csec = clean(env.get("YT_ANALYTICS_CLIENT_ID")), clean(env.get("YT_ANALYTICS_CLIENT_SECRET"))
    out = {"client_id": {**shape(env.get("YT_ANALYTICS_CLIENT_ID")),
                         "format_ok": bool(re.fullmatch(r"\d+-[a-z0-9]+\.apps\.googleusercontent\.com", cid))},
           "client_secret": {**shape(env.get("YT_ANALYTICS_CLIENT_SECRET")), "format_ok": csec.startswith("GOCSPX-")},
           "refresh_tokens": {}, "identical_refresh_tokens": []}
    seen: dict[str, list[str]] = {}
    for channel, name in secret_names.items():
        v = clean(env.get(name))
        out["refresh_tokens"][channel] = {"secret": name, "kind": kind_of_refresh(v), **shape(env.get(name))}
        if v:
            seen.setdefault(v, []).append(channel)
    out["identical_refresh_tokens"] = [chs for chs in seen.values() if len(chs) > 1]
    return out


def _post(data: dict, opener: Callable[..., Any]) -> tuple[int, dict]:
    req = urllib.request.Request(TOKEN_URL, data=urllib.parse.urlencode(data).encode(), method="POST",
                                 headers={"Content-Type": "application/x-www-form-urlencoded", "Accept": "application/json"})
    try:
        with opener(req, timeout=30) as r:
            return 200, json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        try:
            body = json.loads(e.read().decode("utf-8", "replace") or "{}")
        except ValueError:
            body = {}
        return e.code, body


def classify(code: int, body: dict) -> str:
    if code == 200 and body.get("access_token"):
        return "OK"
    err, desc = str(body.get("error", "")), str(body.get("error_description", ""))
    if err == "invalid_client":
        return "CLIENT_REJECTED"
    if err == "unauthorized_client":
        return "TOKEN_FOREIGN_CLIENT"
    if err == "invalid_grant" and "expired or revoked" in desc.lower():
        return "TOKEN_REVOKED_OR_EXPIRED"
    if err == "invalid_grant":
        return "TOKEN_NOT_A_REFRESH_TOKEN_FOR_THIS_CLIENT"
    return f"OAUTH_ERROR {err or code}"


def probe_client(client_id: str, client_secret: str, opener: Callable[..., Any] = urllib.request.urlopen) -> str:
    """Valid client + bogus token -> invalid_grant (CLIENT_ACCEPTED). Wrong pair -> invalid_client (CLIENT_REJECTED)."""
    if not client_id or not client_secret:
        return "CLIENT_MISSING"
    code, body = _post({"client_id": client_id, "client_secret": client_secret, "grant_type": "refresh_token",
                        "refresh_token": "1//omega-diagnostic-probe-not-a-token"}, opener)
    c = classify(code, body)
    return "CLIENT_ACCEPTED" if c.startswith("TOKEN_") else c


def exchange(client_id: str, client_secret: str, refresh_token: str, opener: Callable[..., Any] = urllib.request.urlopen) -> dict:
    """Refresh once. Returns {status, access_token?, scopes?, error?}. The access token is for in-memory use only."""
    code, body = _post({"client_id": client_id, "client_secret": client_secret, "grant_type": "refresh_token",
                        "refresh_token": refresh_token}, opener)
    status = classify(code, body)
    if status != "OK":
        return {"status": status, "error": f"{body.get('error', code)}: {str(body.get('error_description', ''))[:120]}"}
    scopes = str(body.get("scope", "")).split()
    out = {"status": "OK", "access_token": body["access_token"], "scopes": scopes}
    missing = [s for s in REQUIRED_SCOPES if s not in scopes] if scopes else []   # no scope field: the report call decides
    if missing:
        out.update(status="SCOPE_MISSING", missing_scopes=missing)
    if WRITE_SCOPES & set(scopes):
        out.update(status="SCOPE_TOO_BROAD", note="token carries a write scope; the read-only collector refuses it")
    return out


FIX = {
    "TOKEN_NOT_A_REFRESH_TOKEN_FOR_THIS_CLIENT": "Re-issue in OAuth Playground with 'Use your own OAuth credentials' ticked (this client), copy the Refresh token (starts 1//) from Step 2",
    "TOKEN_FOREIGN_CLIENT": "Token was minted by a different OAuth client (e.g. Playground's default): re-issue with 'Use your own OAuth credentials' ticked",
    "TOKEN_REVOKED_OR_EXPIRED": "Re-issue the token now that the app is In production (Testing-mode tokens die after 7 days)",
    "CLIENT_REJECTED": "Client id/secret pair rejected: copy both from the same OAuth client in Google Cloud",
    "SCOPE_MISSING": "Re-issue with both scopes: yt-analytics.readonly and youtube.readonly",
    "SCOPE_TOO_BROAD": "Re-issue with only the two read-only scopes",
    "WRONG_CHANNEL": "Re-issue while the correct channel (brand account) is selected at sign-in",
}

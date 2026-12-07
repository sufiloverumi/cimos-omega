"""Daily public-page checks run from GitHub Actions (the runner can reach the web; agent sandboxes cannot).

1. Site compliance (YouTube API Developer Policies III.A): fetches the privacy policy and terms pages that the OAuth
   consent screen links, and checks each required element. Result: PASS, MISSING <items>, or UNREACHABLE.
2. API watch: fingerprints the official YouTube Data API revision history and reference index, and flags when they
   change or first mention a Community `posts` resource. The live endpoint probe stays in analytics_collect.

Read-only: plain HTTPS GETs of public pages, standard library only, no credentials. Writes one JSON file.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import re
import urllib.request
from datetime import datetime, timezone

SITE = "https://daaslivemediagroup.com"
PAGES = {"privacy": f"{SITE}/privacy", "terms": f"{SITE}/terms"}
API_DOCS = {
    "revision_history": "https://developers.google.com/youtube/v3/revision_history",
    "reference_index": "https://developers.google.com/youtube/v3/docs",
}

# Each requirement: list of alternative regexes; any one match satisfies it (case-insensitive, on visible text + links).
REQUIRED = {
    "privacy": {
        "names_youtube_api_services": [r"youtube api services"],
        "links_google_privacy_policy": [r"policies\.google\.com/privacy", r"google\.com/policies/privacy"],
        "describes_data_collected": [r"(information|data)\s+(we|that we)\s+(collect|access|receive|store)", r"we (collect|access|receive)"],
        "describes_use_and_sharing": [r"(share|disclose|third[- ]part)"],
        "describes_retention": [r"retain|retention|delete[ds]? (within|after)|stored for"],
        "explains_revocation": [r"security\.google\.com/settings/security/permissions", r"myaccount\.google\.com/(connections|permissions)"],
        "gives_contact": [r"[\w.+-]+@[\w-]+\.[\w.]+", r"contact (us|form)"],
    },
    "terms": {
        "names_youtube_api_services": [r"youtube api services"],
        "binds_youtube_terms_of_service": [r"youtube\.com/t/terms"],
        "links_google_privacy_policy": [r"policies\.google\.com/privacy", r"google\.com/policies/privacy"],
    },
}


def visible_text(raw: str) -> str:
    """Page text plus every href, so a link counts even when its label is plain words."""
    hrefs = " ".join(re.findall(r'href\s*=\s*["\']([^"\']+)', raw, flags=re.I))
    body = re.sub(r"<(script|style)\b.*?</\1>", " ", raw, flags=re.S | re.I)
    body = re.sub(r"<[^>]+>", " ", body)
    return re.sub(r"\s+", " ", html.unescape(body + " " + hrefs)).strip()


def check_text(kind: str, text: str) -> dict:
    t = text.lower()
    found = {k: any(re.search(p, t) for p in pats) for k, pats in REQUIRED[kind].items()}
    missing = [k for k, ok in found.items() if not ok]
    return {"checks": found, "missing": missing, "status": "PASS" if not missing else "MISSING"}


def fetch(url: str, timeout: int = 20) -> tuple[int | None, str, str]:
    req = urllib.request.Request(url, headers={"User-Agent": "OMEGA-compliance-check/1.0 (+read-only)"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, r.geturl(), r.read(2_000_000).decode("utf-8", "replace")
    except urllib.error.HTTPError as e:  # keep who answered (Server header) and the start of the error page
        body = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", e.read(4000).decode("utf-8", "replace")))[:300]
        return e.code, url, f"server={e.headers.get('Server', '')}; body={body.strip()}"
    except Exception as e:  # network, TLS, timeout: keep the reason (DNS failure, refused, certificate error)
        reason = getattr(e, "reason", e)
        return None, url, f"{type(e).__name__}: {reason}"[:200]


VARIANTS = ("https://www.daaslivemediagroup.com", "http://daaslivemediagroup.com")


def probe_variants(get=fetch) -> dict:
    """When the canonical pages fail: does the site answer at www. or over plain http? Diagnosis only."""
    res = {}
    for base in VARIANTS:
        code, final, raw = get(base + "/privacy")
        res[base] = {"http": code, "final_url": final, "error": raw if code != 200 else ""}
    return res


def check_site(get=fetch) -> dict:
    out = {}
    for kind, url in PAGES.items():
        code, final, raw = get(url)
        if code != 200 or not raw:
            out[kind] = {"url": url, "status": "UNREACHABLE", "http": code, "error": raw}
            continue
        text = visible_text(raw)
        out[kind] = {"url": url, "final_url": final, "http": code, "chars": len(text), **check_text(kind, text)}
    states = {v["status"] for v in out.values()}
    out["status"] = "PASS" if states == {"PASS"} else ("UNREACHABLE" if "UNREACHABLE" in states else "MISSING")
    if out["status"] == "UNREACHABLE":
        out["variants"] = probe_variants(get)
    return out


def watch_docs(prev: dict | None, get=fetch) -> dict:
    prev = prev or {}
    out = {}
    for key, url in API_DOCS.items():
        code, _, raw = get(url)
        if code != 200 or not raw:
            out[key] = {"url": url, "status": "UNREACHABLE", "http": code, "sha256": prev.get(key, {}).get("sha256")}
            continue
        text = visible_text(raw)
        digest = hashlib.sha256(text.encode()).hexdigest()
        posts = bool(re.search(r"\bposts\.(insert|list)\b|/youtube/v3/docs/posts\b|community posts?", text, flags=re.I))
        old = prev.get(key, {})
        out[key] = {"url": url, "status": "OK", "sha256": digest,
                    "changed": bool(old.get("sha256")) and old.get("sha256") != digest,
                    "mentions_posts_resource": posts,
                    "posts_newly_mentioned": posts and not old.get("mentions_posts_resource", False) and bool(old)}
    out["alert"] = any(v.get("posts_newly_mentioned") for v in out.values() if isinstance(v, dict))
    return out


def run(prev: dict | None, now: str, get=fetch) -> dict:
    prev = prev or {}
    return {"schema": 1, "checked_at": now, "site": check_site(get),
            "api_docs": watch_docs(prev.get("api_docs"), get),
            "note": "Public pages only; read-only GETs. Site: YouTube API Developer Policies III.A. Docs: Community posts API watch."}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--state", required=True, help="previous/next state file (read then overwritten)")
    a = ap.parse_args(argv)
    try:
        prev = json.load(open(a.state, encoding="utf-8"))
    except (OSError, ValueError):
        prev = {}
    res = run(prev, datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"))
    with open(a.state, "w", encoding="utf-8") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    print(json.dumps({"site": res["site"]["status"],
                      "missing": {k: v.get("missing") for k, v in res["site"].items() if isinstance(v, dict)},
                      "docs_alert": res["api_docs"]["alert"]}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

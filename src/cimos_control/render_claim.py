"""Render-job claim client.

Distinguishes an empty queue (explicit) from upstream failure (loud).
Only HTTP 204, or HTTP 200 with a JSON body {"job": null} / {} , means "no job".
Everything else that is not a valid job object raises ClaimError.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Callable

TRANSIENT = (429, 500, 502, 503, 504)


class ClaimError(RuntimeError):
    """Upstream failure: must fail the workflow, never be read as an empty queue."""


def _classify(status: int, ctype: str, body: str) -> tuple[str, str]:
    """Return ("none"|"job"|"retry", payload)."""
    body = (body or "").strip()
    if status == 204:
        return "none", ""
    if status != 200:
        raise ClaimError(f"CLAIM_UNEXPECTED_STATUS {status}")
    if "json" not in (ctype or "").lower():
        return "retry", f"CLAIM_NON_JSON_CONTENT_TYPE {ctype!r}"
    if not body:
        return "retry", "CLAIM_EMPTY_BODY_WITH_200"
    try:
        doc = json.loads(body)
    except json.JSONDecodeError:
        return "retry", "CLAIM_INVALID_JSON"
    if not isinstance(doc, dict):
        raise ClaimError("CLAIM_JSON_NOT_OBJECT")
    if not doc or doc.get("job", "") is None:
        return "none", ""
    if not doc.get("content_id") or not doc.get("claim_token"):
        raise ClaimError("CLAIM_JOB_MISSING_IDENTITY")
    return "job", body


def claim(do_request: Callable[[], tuple[int, str, str]], attempts: int = 3,
          sleep: Callable[[float], None] = time.sleep) -> str:
    """Return job JSON text, or "" for a verified-empty queue. Raise ClaimError otherwise."""
    last = "CLAIM_NO_ATTEMPT"
    for n in range(1, attempts + 1):
        try:
            status, ctype, body = do_request()
        except urllib.error.HTTPError as exc:
            if exc.code in TRANSIENT:
                last = f"CLAIM_HTTP_{exc.code}"
            else:  # 401/403/404/etc: configuration or auth failure, not an empty queue
                raise ClaimError(f"CLAIM_HTTP_{exc.code}") from exc
        except (urllib.error.URLError, TimeoutError) as exc:
            last = f"CLAIM_NETWORK {type(exc).__name__}"
        else:
            kind, payload = _classify(status, ctype, body)
            if kind in ("none", "job"):
                return payload
            last = payload
        if n < attempts:
            sleep(n * 5)
    raise ClaimError(f"{last} after {attempts} attempts")


def http_request(url: str, secret: str, timeout: int = 60) -> tuple[int, str, str]:
    req = urllib.request.Request(
        url, method="POST", data=b"{}",
        headers={"Authorization": f"Bearer {secret}", "Content-Type": "application/json",
                 "Accept": "application/json", "User-Agent": "CIMOS-Renderer/1.2"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers.get("Content-Type", ""), r.read().decode(errors="replace")


def main() -> int:
    import os
    body = claim(lambda: http_request(os.environ["CIMOS_RENDER_CLAIM_URL"],
                                      os.environ["CIMOS_RENDER_SHARED_SECRET"]))
    with open(os.environ["GITHUB_OUTPUT"], "a") as fh:
        if not body:
            fh.write("has_job=false\n")
        else:
            fh.write("has_job=true\njob_json<<CIMOS_JOB_EOF\n" + body + "\nCIMOS_JOB_EOF\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

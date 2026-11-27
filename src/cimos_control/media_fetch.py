"""Alternative media retrieval: local inbox first, then URLs, with a per-host circuit breaker.

A host that fails DNS/connection once is skipped for the rest of the run (and across runs
if the caller persists `dead_hosts`). Every retrieved file is verified before it is kept.
"""
from __future__ import annotations

import os
import shutil
import socket
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Callable

from .media_verify import verify

MAX_BYTES = 200 * 1024 * 1024


def default_opener(url: str, timeout: int = 60) -> bytes:
    with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 (https/http only, checked below)
        data = r.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("TOO_LARGE")
    return data


def _is_connect_failure(exc: BaseException) -> bool:
    reason = getattr(exc, "reason", exc)
    return isinstance(reason, (socket.gaierror, ConnectionError, TimeoutError, socket.timeout))


def fetch_asset(filename: str, candidates: list[dict], dest_dir: Path, *, opener: Callable[[str], bytes] = default_opener,
                dead_hosts: set[str] | None = None, known_hashes: dict[str, str] | None = None) -> dict:
    """candidates: [{"kind":"local","location":"<dir>"} | {"kind":"url","location":"https://..."}]"""
    dead = dead_hosts if dead_hosts is not None else set()
    seen = known_hashes if known_hashes is not None else {}
    dest_dir.mkdir(parents=True, exist_ok=True)
    final = dest_dir / filename
    attempts = []
    for cand in candidates:
        kind, loc = cand.get("kind"), str(cand.get("location", ""))
        part = dest_dir / (filename + ".part")
        try:
            if kind == "local":
                src = next((p for p in Path(loc).rglob(filename) if p.is_file()), None) if Path(loc).is_dir() else None
                if src is None:
                    attempts.append({"source": loc, "result": "NOT_FOUND"}); continue
                shutil.copyfile(src, part)
            elif kind == "url":
                u = urllib.parse.urlparse(loc)
                if u.scheme not in ("http", "https") or not u.hostname:
                    attempts.append({"source": loc, "result": "UNSUPPORTED_URL"}); continue
                if u.hostname in dead:
                    attempts.append({"source": loc, "result": "SKIPPED_DEAD_HOST"}); continue
                try:
                    part.write_bytes(opener(loc))
                except (urllib.error.URLError, OSError, ValueError) as exc:
                    if _is_connect_failure(exc):
                        dead.add(u.hostname)
                    attempts.append({"source": loc, "result": f"FETCH_FAILED {type(exc).__name__}"}); continue
            else:
                attempts.append({"source": loc, "result": "UNKNOWN_KIND"}); continue
            res = verify(part)
            if not res["ok"]:
                attempts.append({"source": loc, "result": "REJECTED " + ";".join(res["problems"])[:120]}); continue
            if res["sha256"] in seen:
                attempts.append({"source": loc, "result": f"DUPLICATE_OF {seen[res['sha256']]}"}); continue
            os.replace(part, final)
            seen[res["sha256"]] = filename
            return {"filename": filename, "status": "RETRIEVED", "source": loc, "sha256": res["sha256"],
                    "bytes": res["bytes"], "duration_s": res.get("duration_s"), "attempts": attempts}
        finally:
            part.unlink(missing_ok=True)
    return {"filename": filename, "status": "NOT_RETRIEVED", "attempts": attempts}

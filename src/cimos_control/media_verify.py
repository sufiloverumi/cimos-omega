"""Offline MP4 verifier for retrieved assets (ffprobe + sha256). No network, no publishing."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REQUIRED = {"codec_v": "h264", "codec_a": "aac", "width": 1080, "height": 1920, "fps": 30.0, "sar": "1:1"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def probe(path: Path) -> dict:
    out = subprocess.run(["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", str(path)],
                         capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise ValueError(f"FFPROBE_FAILED {out.stderr.strip()[:200]}")
    return json.loads(out.stdout)


def _fps(rate: str) -> float:
    n, _, d = rate.partition("/")
    return float(n) / float(d or 1) if float(d or 1) else 0.0


def verify(path: Path) -> dict:
    """Return {"ok": bool, "problems": [...], ...}. Never raises on a bad video."""
    res = {"file": path.name, "bytes": path.stat().st_size if path.exists() else 0, "problems": []}
    if not path.exists() or res["bytes"] <= 0:
        res.update(ok=False, problems=["EMPTY_OR_MISSING"])
        return res
    res["sha256"] = sha256_file(path)
    try:
        info = probe(path)
    except (ValueError, subprocess.TimeoutExpired) as exc:
        res.update(ok=False, problems=[f"NOT_A_VALID_MEDIA_FILE {exc}"])
        return res
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    if v is None:
        res["problems"].append("NO_VIDEO_STREAM")
    else:
        got = {"codec_v": v.get("codec_name"), "width": v.get("width"), "height": v.get("height"),
               "fps": round(_fps(v.get("avg_frame_rate", "0/1")), 2), "sar": v.get("sample_aspect_ratio", "1:1")}
        for k in ("codec_v", "width", "height", "fps", "sar"):
            if got[k] != REQUIRED[k]:
                res["problems"].append(f"{k.upper()}_MISMATCH want={REQUIRED[k]} got={got[k]}")
        res["video"] = got
    if a is None:
        res["problems"].append("NO_AUDIO_STREAM")
    elif a.get("codec_name") != REQUIRED["codec_a"]:
        res["problems"].append(f"CODEC_A_MISMATCH want=aac got={a.get('codec_name')}")
    res["duration_s"] = float(info.get("format", {}).get("duration") or 0)
    res["ok"] = not res["problems"]
    return res


def verify_many(paths: list[Path]) -> list[dict]:
    results, seen = [], {}
    for p in paths:
        r = verify(p)
        h = r.get("sha256")
        if h and h in seen:
            r["ok"] = False
            r["problems"].append(f"DUPLICATE_OF {seen[h]}")
        elif h:
            seen[h] = p.name
        results.append(r)
    return results


if __name__ == "__main__":
    rs = verify_many([Path(a) for a in sys.argv[1:]])
    print(json.dumps(rs, indent=2))
    raise SystemExit(0 if all(r["ok"] for r in rs) else 1)

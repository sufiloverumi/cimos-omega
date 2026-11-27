"""Executable recovery run (read-only). Fixed steps, durable checkpoint, no connector discovery, never publishes.

  python -m cimos_control.recovery_run --ckpt state.json --inventory artifact_inventory.json \
      --sums SHA256SUMS --inbox ./inbox --manifest seven_assets_recovery_manifest.json --out ./retrieved
Network use: GitHub REST via the `gh` CLI (read-only). Asset URLs are used only with --allow-url.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

from .av_checks import run_checks
from .media_fetch import fetch_asset
from .recovery_controller import Blocked, Step, run

REPO = "sufiloverumi/cimos-omega"


def step_inventory(a):
    def fn(ctx):
        out = subprocess.run(["gh", "api", f"repos/{REPO}/actions/artifacts?per_page=100", "--jq",
                              "[.artifacts[]|{id:(.id|tostring),expired}]"], capture_output=True, text=True)
        if out.returncode != 0:
            raise Blocked(f"GH_API_UNAVAILABLE {out.stderr.strip()[:120]}")
        live = {x["id"]: x["expired"] for x in json.loads(out.stdout)}
        want = {x["artifact_id"] for x in json.loads(Path(a.inventory).read_text())["artifacts"]}
        return {"expected": len(want), "live": len(live), "missing": sorted(want - set(live)), "expired": sorted(k for k, v in live.items() if v)}
    return fn


def step_preserved(a):
    def fn(ctx):
        sums = Path(a.sums)
        if not sums.is_file():
            raise Blocked("HUMAN_ACTION: run preserve_artifacts.sh and provide SHA256SUMS")
        lines = [ln.split() for ln in sums.read_text().splitlines() if ln.strip()]
        want = {x["artifact_id"] for x in json.loads(Path(a.inventory).read_text())["artifacts"]}
        have = {Path(ln[1].lstrip("*")).stem for ln in lines}
        if want - have:
            raise Blocked(f"HUMAN_ACTION: hashes missing for {sorted(want - have)}")
        return {"hashed": len(have)}
    return fn


def step_retrieve(a):
    def fn(ctx):
        man = json.loads(Path(a.manifest).read_text())
        seen, dead, res = {}, set(), []
        for asset in man["assets"]:
            cands = [{"kind": "local", "location": a.inbox}]
            if a.allow_url and asset.get("media_url"):
                cands.append({"kind": "url", "location": asset["media_url"]})
            res.append(fetch_asset(asset["filename"], cands, Path(a.out), known_hashes=seen, dead_hosts=dead))
        got = [r for r in res if r["status"] == "RETRIEVED"]
        if not got:
            raise Blocked(f"HUMAN_ACTION: place the MP4 files in {a.inbox}; 0 of {len(res)} retrieved")
        return {"retrieved": len(got), "missing": [r["filename"] for r in res if r["status"] != "RETRIEVED"], "files": got}
    return fn


def step_qa(a):
    def fn(ctx):
        files = ctx["data"]["retrieve"]["files"]
        exc = json.loads(Path(a.duration_exception).read_text()) if getattr(a, "duration_exception", None) else None
        rep = [run_checks(Path(a.out) / f["filename"], duration_exception=exc) for f in files]
        return {"results": [{"file": r["file"], "verdict": r["verdict"], "problems": r["technical"]["problems"]} for r in rep]}
    return fn


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    for k in ("ckpt", "inventory", "sums", "inbox", "manifest", "out"):
        ap.add_argument("--" + k, required=True)
    ap.add_argument("--allow-url", action="store_true"); ap.add_argument("--duration-exception")
    a = ap.parse_args(argv)
    steps = [Step("inventory", step_inventory(a)), Step("preserved", step_preserved(a)), Step("retrieve", step_retrieve(a)), Step("qa", step_qa(a))]
    r = run(steps, Path(a.ckpt), owner="recovery_run")
    print(json.dumps(r))
    return 0 if r["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    sys.exit(main())

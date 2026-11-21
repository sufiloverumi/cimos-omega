#!/usr/bin/env python3
"""Fail-closed, read-only FIFO render admission from the authoritative DAAS manifest.

Does not render, approve, schedule, consume credits, or start GitHub Actions.
Produces exactly one next candidate, or an explicit reason for refusing.
"""
import argparse
import json
from pathlib import Path
from validate_daas_queue import CHANNELS, LIMITS, validate

PENDING = {"RESEARCH_PENDING", "SCRIPT_READY", "RENDER_READY"}
IN_FLIGHT = {"RENDERING"}
OUTSTANDING = {"EDITORIAL_APPROVED", "SCHEDULED", "RENDERED_REVIEW_REQUIRED", "RENDERING"}

def plan(manifest, verified_budget=False, verified_storage=False, repo_root=None,
         external_jobs_reconciled=False, external_render_active=False):
    # Never admit a render from fabricated or missing source/script paths.
    root = (Path(repo_root) if repo_root is not None else Path(__file__).resolve().parent.parent).resolve()
    errors, _, _ = validate(manifest)
    if errors:
        return {"admitted": False, "reason": "manifest_invalid", "errors": errors}
    items = manifest["items"]
    # Manifest alone cannot reveal running GitHub jobs. Refuse until independently reconciled.
    if not external_jobs_reconciled:
        return {"admitted": False, "reason": "github_inflight_jobs_not_reconciled"}
    if external_render_active:
        return {"admitted": False, "reason": "external_render_already_in_flight"}
    if any(i.get("status") in IN_FLIGHT for i in items):
        return {"admitted": False, "reason": "render_already_in_flight"}
    outstanding = [i for i in items if i.get("status") in OUTSTANDING]
    if len(outstanding) >= 21:
        return {"admitted": False, "reason": "outstanding_inventory_cap"}
    if not verified_budget or not verified_storage:
        return {"admitted": False, "reason": "live_compute_and_storage_verification_required"}
    # Never allow a candidate to skip a predecessor still under editorial review,
    # even when the predecessor has technically completed rendering.
    candidates = []
    for channel in CHANNELS:
        ordered = sorted((i for i in items if i["channel"] == channel), key=lambda i: i["sequence"])
        if sum(i["status"] in OUTSTANDING for i in ordered) >= LIMITS[channel]:
            continue
        for item in ordered:
            if item["status"] == "PUBLISHED":
                continue
            if item["status"] == "RENDER_READY":
                if not item.get("script_path") or not item.get("source_evidence_path"):
                    break
                if not item.get("render_assets_verified") or not item.get("commercial_rights_verified"):
                    break
                paths = [Path(item["script_path"]), Path(item["source_evidence_path"])]
                # Resolve symlinks and reject paths escaping the checked-out repository.
                # Empty placeholder files are not valid production evidence.
                def usable(p):
                    if p.is_absolute() or ".." in p.parts:
                        return False
                    resolved = (root / p).resolve()
                    return (resolved.is_relative_to(root) and resolved.is_file()
                            and resolved.stat().st_size > 0)
                if not all(usable(p) for p in paths):
                    break
                candidates.append(item)
            # Earlier unfinished item blocks later FIFO items, even if later are ready.
            break
    if not candidates:
        return {"admitted": False, "reason": "no_fifo_ready_sourced_licensed_candidate"}
    # A repository file existing is insufficient evidence that it is a usable script.
    # Require non-placeholder text with enough substance for a narrated Short.
    def substantive_script(item):
        script = (root / item["script_path"]).read_text(encoding="utf-8", errors="replace").strip()
        words = script.split()
        return len(words) >= 60 and len(set(w.lower() for w in words)) >= 25
    candidates = [item for item in candidates if substantive_script(item)]
    if not candidates:
        return {"admitted": False, "reason": "fifo_script_not_substantive"}
    # Empty channels first; then lowest outstanding stock, then stable channel/sequence.
    stock = {c: sum(i["channel"] == c and i["status"] in OUTSTANDING for i in items) for c in CHANNELS}
    candidates.sort(key=lambda i: (stock[i["channel"]] != 0, stock[i["channel"]],
                                   CHANNELS.index(i["channel"]), i["sequence"]))
    i = candidates[0]
    return {"admitted": True, "content_id": i["content_id"], "channel": i["channel"],
            "sequence": i["sequence"], "script_path": i["script_path"],
            "source_evidence_path": i["source_evidence_path"],
            "render_triggered": False, "editorial_approved": False}

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", nargs="?", default="ops/daas-production-queue-v1.json")
    parser.add_argument("--budget-verified", action="store_true")
    parser.add_argument("--storage-verified", action="store_true")
    parser.add_argument("--github-jobs-reconciled", action="store_true")
    parser.add_argument("--external-render-active", action="store_true")
    args = parser.parse_args()
    data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    result = plan(data, args.budget_verified, args.storage_verified,
                  external_jobs_reconciled=args.github_jobs_reconciled,
                  external_render_active=args.external_render_active)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["admitted"] else 2)

if __name__ == "__main__":
    main()

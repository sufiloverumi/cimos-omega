#!/usr/bin/env python3
"""Offline DAAS render contract: validate one manifest item without starting compute.

Fail closed. Produces a proposed output specification, not editorial approval,
a successful render, or permission to publish.
"""
import argparse
import json
import re
from pathlib import PurePosixPath
from urllib.parse import urlsplit

CHANNELS = frozenset(("DAAS-Luxury", "DAAS-Tech", "DAAS-Finance",
                      "DAAS-Business", "The Money Systems", "DAAS-Facts"))
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*-20[0-9]{6}-[0-9]{2}$")

def contract(item):
    errors = []
    if not isinstance(item, dict):
        raise ValueError("Manifest item must be an object")
    cid = item.get("content_id")
    if not isinstance(cid, str) or not ID_RE.fullmatch(cid):
        errors.append("invalid_content_id")
    if item.get("channel") not in CHANNELS:
        errors.append("unauthorized_channel")
    script = item.get("script_path")
    if not isinstance(script, str) or not script.startswith("scripts/") or not script.endswith(".md") or ".." in PurePosixPath(script).parts:
        errors.append("invalid_script_path")
    sources = item.get("source_urls")
    if not isinstance(sources, list) or not sources or any(
        not isinstance(url, str) or urlsplit(url).scheme != "https" or
        not urlsplit(url).hostname or urlsplit(url).username or urlsplit(url).password
        for url in sources
    ):
        errors.append("missing_or_invalid_source_urls")
    if item.get("script_editorial_approved") is not True:
        errors.append("script_editorial_approval_missing")
    if item.get("visual_rights_verified") is not True:
        errors.append("visual_rights_verification_missing")
    if item.get("status") not in ("SCRIPT_APPROVED", "RENDER_READY"):
        errors.append("invalid_render_state")
    if item.get("render_artifact_id") or item.get("media_sha256") or item.get("r2_public_url") or item.get("media_url"):
        errors.append("existing_render_must_not_be_repeated")
    attempts = item.get("render_attempts")
    if type(attempts) is not int or not 0 <= attempts <= 1:
        errors.append("render_attempt_counter_missing_or_exceeded")
    return {
        "content_id": cid, "channel": item.get("channel"),
        "eligible_for_dispatch_review": not errors, "cloud_job_triggered": False,
        "publishing_authorized": False, "errors": errors,
        "render_spec": {
            "width": 1080, "height": 1920, "fps": 30, "sar": "1:1",
            "video_codec": "libx264", "pixel_format": "yuv420p",
            "audio_codec": "aac", "voice_engine": "kokoro",
            "captions_required": True, "safe_zone_preview_required": True,
            "loudness_measurement_required": True,
            "human_listening_required": True, "editorial_review_required": True,
            "sha256_required": True, "r2_public_byte_verification_required": True,
            "buffer_provider_confirmation_required": True
        }
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--content-id", required=True)
    args = parser.parse_args()
    with open(args.manifest, encoding="utf-8") as fh:
        items = json.load(fh)["items"]
    matches = [item for item in items if item.get("content_id") == args.content_id]
    if len(matches) != 1:
        raise SystemExit("Expected exactly one authoritative content ID")
    print(json.dumps(contract(matches[0]), indent=2))

if __name__ == "__main__":
    main()

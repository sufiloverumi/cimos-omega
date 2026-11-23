#!/usr/bin/env python3
"""Offline manifest-to-AV reconciliation. Never publishes or triggers a render."""
import argparse
import json
from pathlib import Path
try:
    from .validate_render_av_offline import check
except ImportError:
    from validate_render_av_offline import check

def reconcile(manifest, content_id, probe, *, media_sha256=None):
    items = manifest.get("items", []) if isinstance(manifest, dict) else []
    matches = [x for x in items if isinstance(x, dict) and x.get("content_id") == content_id]
    if len(matches) != 1:
        raise ValueError("Content ID missing or duplicated in authoritative manifest")
    item = matches[0]
    result = check(probe, item["channel"], expected_content_id=content_id)
    issues = list(result["issues"])
    if item.get("status") not in ("RENDERED_REVIEW_REQUIRED", "AV_REVIEW_REQUIRED"):
        issues.append("manifest_not_in_rendered_review_state")
    if item.get("publish_authorized") is True:
        issues.append("manifest_premature_publication_authorization")
    if media_sha256 is not None:
        import re
        if not isinstance(media_sha256, str) or not re.fullmatch(r"[0-9a-f]{64}", media_sha256):
            issues.append("invalid_media_sha256")
        elif not item.get("media_sha256"):
            issues.append("manifest_media_hash_missing")
        elif item["media_sha256"] != media_sha256:
            issues.append("manifest_media_hash_mismatch")
        if isinstance(media_sha256, str) and re.fullmatch(r"[0-9a-f]{64}", media_sha256):
            collisions = [other for other in items if isinstance(other, dict)
                          and other.get("content_id") != content_id
                          and other.get("media_sha256") == media_sha256]
            if collisions:
                issues.append("media_hash_reused_by_other_content_id")
    result["issues"] = issues
    result["technical_pass"] = not issues
    result["publication_authorized"] = False
    result["review_required"] = [
        "editorial", "human_listening", "caption_readability", "loudness",
        "mobile_preview", "visual_rights", "science_diagram_accuracy"
    ]
    return result

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", required=True)
    p.add_argument("--content-id", required=True)
    p.add_argument("--ffprobe-json", required=True)
    p.add_argument("--media-sha256")
    a = p.parse_args()
    result = reconcile(json.loads(Path(a.manifest).read_text()),
                       a.content_id, json.loads(Path(a.ffprobe_json).read_text()),
                       media_sha256=a.media_sha256)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["technical_pass"] else 1)

if __name__ == "__main__":
    main()

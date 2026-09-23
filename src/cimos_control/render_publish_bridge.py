"""Turn a certified renderer artifact into a publish manifest."""

from __future__ import annotations

import argparse
import json
from pathlib import Path


def _publish_urls(doc: dict, source: Path, media: Path) -> tuple[str, str]:
    media_url = str(doc.get("media_url", "")).strip()
    metadata_url = str(doc.get("metadata_url", "")).strip()
    if doc.get("r2_verified") is True and media_url.startswith("https://") and metadata_url.startswith("https://"):
        return media_url, metadata_url
    return media.resolve().as_uri(), source.resolve().as_uri()


def prepare(outbox: Path, ledger_path: Path, target: Path) -> dict[str, str]:
    manifests = list(outbox.rglob("*.json"))
    if len(manifests) != 1:
        raise ValueError(f"Expected one renderer manifest, found {len(manifests)}")
    source = manifests[0]
    doc = json.loads(source.read_text(encoding="utf-8"))
    if (doc.get("status"), doc.get("final_av_qa_status"), doc.get("vnext_certified")) != (
        "READY", "FINAL_AV_QA_PASS", True
    ):
        raise ValueError("Renderer artifact is not certified READY")
    content_id = str(doc.get("content_id", ""))
    channel_key = str(doc.get("channel_key", ""))
    claim_token = str(doc.get("claim_token", ""))
    key = str(doc.get("durable_key", ""))
    if not all((content_id, channel_key, claim_token, key)) or key != source.stem:
        raise ValueError("Renderer artifact identity is missing or inconsistent")
    media = source.with_name(str(doc.get("durable_media_name", "")))
    if not media.is_file() or not media.stat().st_size:
        raise ValueError("Renderer media is missing or empty")
    ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
    matches = [
        d for d in ledger.get("demands", [])
        if d.get("claim_token") == claim_token
        and d.get("channel_key") == channel_key
        and d.get("generation_state") == "RENDERED_READY"
    ]
    if len(matches) != 1:
        raise ValueError("No unique RENDERED_READY demand matches artifact claim")
    media_url, metadata_url = _publish_urls(doc, source, media)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps({"items": [{
        "channel_key": channel_key,
        "content_id": content_id,
        "media_url": media_url,
        "metadata_url": metadata_url,
        "final_av_qa_status": "FINAL_AV_QA_PASS",
        "vnext_certified": True,
    }]}) + "\n", encoding="utf-8")
    return {"channel_key": channel_key, "manifest_path": str(target), "claim_token": claim_token}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--outbox", type=Path, required=True)
    parser.add_argument("--ledger", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, required=True)
    parser.add_argument("--github-output", type=Path, required=True)
    args = parser.parse_args()
    result = prepare(args.outbox, args.ledger, args.manifest)
    with args.github_output.open("a", encoding="utf-8") as output:
        for key, value in result.items():
            output.write(f"{key}={value}\n")


if __name__ == "__main__":
    main()

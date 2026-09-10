from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from .provider_ledger import ProviderLedger
from .youtube_direct import load_certified_metadata, publish_from_r2, recover_provider_video


def _write_json(path: str | Path, payload: dict) -> None:
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="CIMOS direct YouTube publisher")
    parser.add_argument("--channel-key", required=True)
    parser.add_argument("--expected-channel-id", required=True)
    parser.add_argument("--content-id", required=True)
    parser.add_argument("--media-url", default="")
    parser.add_argument("--metadata-url", default="")
    parser.add_argument("--privacy-status", choices=["private", "unlisted", "public"], default="public")
    parser.add_argument("--publish-at")
    parser.add_argument("--recover-video-id", default="")
    parser.add_argument("--evidence", default="youtube-provider-evidence.json")
    parser.add_argument("--ledger-dir", default=".cimos-provider-ledger")
    args = parser.parse_args()

    client_id = os.environ.get("YT_CLIENT_ID", "")
    client_secret = os.environ.get("YT_CLIENT_SECRET", "")
    refresh_token = os.environ.get("YT_REFRESH_TOKEN", "")
    missing = [name for name, value in (("YT_CLIENT_ID", client_id),("YT_CLIENT_SECRET", client_secret),("YT_REFRESH_TOKEN", refresh_token)) if not value]
    if missing:
        raise RuntimeError(f"missing required OAuth environment variables: {', '.join(missing)}")

    if args.recover_video_id:
        result = recover_provider_video(
            client_id=client_id,
            client_secret=client_secret,
            refresh_token=refresh_token,
            expected_channel_id=args.expected_channel_id,
            content_id=args.content_id,
            video_id=args.recover_video_id,
        )
    else:
        if not args.media_url or not args.metadata_url:
            raise RuntimeError("media-url and metadata-url are required for a new publish")
        title, description = load_certified_metadata(args.metadata_url)
        result = publish_from_r2(
            client_id=client_id,
            client_secret=client_secret,
            refresh_token=refresh_token,
            expected_channel_id=args.expected_channel_id,
            content_id=args.content_id,
            r2_url=args.media_url,
            title=title,
            description=description,
            privacy_status=args.privacy_status,
            publish_at=args.publish_at,
        )

    evidence = {
        "channel_key": args.channel_key,
        "content_id": args.content_id,
        "expected_channel_id": args.expected_channel_id,
        "media_url": args.media_url,
        "metadata_url": args.metadata_url,
        **result,
    }
    _write_json(args.evidence, evidence)
    ledger_path = ProviderLedger(args.ledger_dir).record_verified(evidence)
    evidence["ledger_record"] = str(ledger_path)
    _write_json(args.evidence, evidence)
    print(json.dumps(evidence, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

import json
from datetime import datetime, timezone
from pathlib import Path


def _read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def _public_verified(evidence):
    return bool(
        evidence
        and evidence.get("state") == "PROVIDER_VERIFIED"
        and evidence.get("privacy_status") == "public"
        and evidence.get("processing_status") == "succeeded"
        and evidence.get("video_id")
    )


def build_dashboard_snapshot(channels_dir=Path("config/channels"), evidence_dir=Path("state/provider-ledgers")):
    channels = []
    evidence_by_channel = {}
    if Path(evidence_dir).exists():
        for path in Path(evidence_dir).glob("*.json"):
            evidence = _read_json(path)
            if evidence and evidence.get("channel_key"):
                evidence_by_channel[evidence["channel_key"].upper()] = evidence

    for path in sorted(Path(channels_dir).glob("*.json")):
        config = _read_json(path)
        if not config or not config.get("channel_key"):
            continue
        key = config["channel_key"].upper()
        evidence = evidence_by_channel.get(key)
        proven = _public_verified(evidence)
        channels.append({
            "channel_key": key,
            "status": "PROVEN" if proven else "UNVERIFIED",
            "public_verified": proven,
            "content_id": evidence.get("content_id") if evidence else None,
            "video_id": evidence.get("video_id") if evidence else None,
            "qa": evidence.get("qa", "UNVERIFIED") if evidence else "UNVERIFIED",
            "ready": evidence.get("ready", "UNVERIFIED") if evidence else "UNVERIFIED",
            "incident": evidence.get("incident") if evidence else None,
            "monetization": evidence.get("monetization", "UNVERIFIED") if evidence else "UNVERIFIED",
            "revenue_usd": evidence.get("revenue_usd") if evidence else None,
        })

    proven = sum(1 for item in channels if item["status"] == "PROVEN")
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "fleet": {
            "registered": len(channels),
            "proven": proven,
            "unverified": len(channels) - proven,
            "health": "PROVEN" if channels and proven == len(channels) else "UNVERIFIED",
        },
        "channels": channels,
    }


def write_snapshot(output=Path("dashboard/status.json")):
    snapshot = build_dashboard_snapshot()
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(snapshot, indent=2) + "\n", encoding="utf-8")
    return snapshot


if __name__ == "__main__":
    write_snapshot()

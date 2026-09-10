from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


VERIFIED_PROVIDER_STATES = {"PROVIDER_VERIFIED", "ALREADY_PROVIDER_VERIFIED"}


def _safe_fragment(value: Any, *, field: str) -> str:
    fragment = str(value or "").strip()
    if (
        not fragment
        or fragment in {".", ".."}
        or "/" in fragment
        or "\\" in fragment
        or ".." in fragment
    ):
        raise ValueError(f"{field} must be a non-empty flat identifier")
    return fragment


class ProviderLedger:
    """Fail-closed durable ledger for provider-verified publications.

    The caller chooses the root. In GitHub Actions the verified records are
    staged locally and then committed into ``ops/provider_ledger`` by the
    workflow. A record is keyed by channel + Content_ID and cannot be replaced
    by a different provider video ID.
    """

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _atomic_json(path: Path, payload: dict[str, Any]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, indent=2, sort_keys=True)
                handle.write("\n")
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def record_path(self, channel_key: str, content_id: str) -> Path:
        channel = _safe_fragment(channel_key, field="channel_key")
        content = _safe_fragment(content_id, field="content_id")
        return self.root / channel / f"{content}.json"

    def record_verified(self, evidence: dict[str, Any]) -> Path:
        state = str(evidence.get("state", "")).strip()
        if state not in VERIFIED_PROVIDER_STATES:
            raise RuntimeError(f"provider state is not verified: {state or '<none>'}")

        channel_key = _safe_fragment(evidence.get("channel_key"), field="channel_key")
        content_id = _safe_fragment(evidence.get("content_id"), field="content_id")
        expected_channel_id = _safe_fragment(
            evidence.get("expected_channel_id"), field="expected_channel_id"
        )
        video_id = _safe_fragment(evidence.get("video_id"), field="video_id")

        readback = evidence.get("readback")
        if not isinstance(readback, dict):
            raise RuntimeError("provider readback is missing")

        readback_video_id = str(readback.get("id", "")).strip()
        if readback_video_id != video_id:
            raise RuntimeError(
                f"provider video mismatch: expected {video_id}, got {readback_video_id or '<none>'}"
            )

        actual_channel_id = str((readback.get("snippet") or {}).get("channelId", "")).strip()
        if actual_channel_id != expected_channel_id:
            raise RuntimeError(
                "provider channel mismatch: "
                f"expected {expected_channel_id}, got {actual_channel_id or '<none>'}"
            )

        status = readback.get("status") or {}
        privacy_status = str(status.get("privacyStatus", "")).strip()
        upload_status = str(status.get("uploadStatus", "")).strip()
        if not privacy_status:
            raise RuntimeError("provider readback is missing privacy status")
        if not upload_status:
            raise RuntimeError("provider readback is missing upload status")

        processing = readback.get("processingDetails") or {}
        processing_status = str(processing.get("processingStatus", "")).strip()
        if not processing_status:
            raise RuntimeError("provider readback is missing processing status")
        if processing_status != "succeeded":
            raise RuntimeError(
                f"provider processing is not complete: processingStatus={processing_status}"
            )

        path = self.record_path(channel_key, content_id)
        if path.exists():
            current = json.loads(path.read_text(encoding="utf-8"))
            current_video_id = str(current.get("video_id", "")).strip()
            if current_video_id != video_id:
                raise RuntimeError(
                    "provider ledger collision: "
                    f"{channel_key}/{content_id} is already bound to {current_video_id or '<none>'}"
                )
            return path

        record = {
            "provider": "youtube",
            "channel_key": channel_key,
            "content_id": content_id,
            "expected_channel_id": expected_channel_id,
            "actual_channel_id": actual_channel_id,
            "video_id": video_id,
            "provider_state": state,
            "privacy_status": privacy_status,
            "upload_status": upload_status,
            "processing_status": processing_status,
            "idempotent_reuse": state == "ALREADY_PROVIDER_VERIFIED",
            "media_url": str(evidence.get("media_url", "")),
            "metadata_url": str(evidence.get("metadata_url", "")),
            "verified_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
            "readback": readback,
        }
        self._atomic_json(path, record)
        return path

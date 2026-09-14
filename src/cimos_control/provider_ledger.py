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
    if not fragment or fragment in {".", ".."} or "/" in fragment or "\\" in fragment or ".." in fragment:
        raise ValueError(f"{field} must be a non-empty flat identifier")
    return fragment

class ProviderLedger:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def verify_route_binding(route: dict[str, Any], evidence: dict[str, Any]) -> None:
        expected_content = _safe_fragment(route.get("content_id"), field="content_id")
        expected_channel = _safe_fragment(route.get("channel_key"), field="channel_key")
        expected_provider = _safe_fragment(route.get("provider"), field="provider").lower()
        expected_provider_id = _safe_fragment(route.get("expected_provider_id"), field="expected_provider_id")
        actual_content = _safe_fragment(evidence.get("content_id"), field="content_id")
        actual_channel = _safe_fragment(evidence.get("channel_key"), field="channel_key")
        actual_provider = _safe_fragment(evidence.get("provider"), field="provider").lower()
        actual_provider_id = _safe_fragment(evidence.get("actual_provider_id"), field="actual_provider_id")
        if actual_content != expected_content:
            raise RuntimeError("route content mismatch")
        if actual_channel != expected_channel:
            raise RuntimeError("route channel mismatch")
        if actual_provider != expected_provider:
            raise RuntimeError("route provider mismatch")
        if actual_provider_id != expected_provider_id:
            raise RuntimeError("route provider identity mismatch")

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
        return self.root / _safe_fragment(channel_key, field="channel_key") / f"{_safe_fragment(content_id, field='content_id')}.json"

    def record_verified(self, evidence: dict[str, Any]) -> Path:
        state = str(evidence.get("state", "")).strip()
        if state not in VERIFIED_PROVIDER_STATES:
            raise RuntimeError(f"provider state is not verified: {state or '<none>'}")
        channel_key = _safe_fragment(evidence.get("channel_key"), field="channel_key")
        content_id = _safe_fragment(evidence.get("content_id"), field="content_id")
        expected_channel_id = _safe_fragment(evidence.get("expected_channel_id"), field="expected_channel_id")
        video_id = _safe_fragment(evidence.get("video_id"), field="video_id")
        readback = evidence.get("readback")
        if not isinstance(readback, dict):
            raise RuntimeError("provider readback is missing")
        if str(readback.get("id", "")).strip() != video_id:
            raise RuntimeError("provider video mismatch")
        actual_channel_id = str((readback.get("snippet") or {}).get("channelId", "")).strip()
        if actual_channel_id != expected_channel_id:
            raise RuntimeError("provider channel mismatch")
        status = readback.get("status") or {}
        privacy_status = str(status.get("privacyStatus", "")).strip()
        upload_status = str(status.get("uploadStatus", "")).strip()
        processing_status = str((readback.get("processingDetails") or {}).get("processingStatus", "")).strip()
        if not privacy_status or not upload_status or processing_status != "succeeded":
            raise RuntimeError("provider processing is not complete")
        path = self.record_path(channel_key, content_id)
        if path.exists():
            current = json.loads(path.read_text(encoding="utf-8"))
            if str(current.get("video_id", "")).strip() != video_id:
                raise RuntimeError("provider ledger collision")
            return path
        record = {
            "provider": "youtube", "channel_key": channel_key, "content_id": content_id,
            "expected_channel_id": expected_channel_id, "actual_channel_id": actual_channel_id,
            "video_id": video_id, "provider_state": state, "privacy_status": privacy_status,
            "upload_status": upload_status, "processing_status": processing_status,
            "idempotent_reuse": state == "ALREADY_PROVIDER_VERIFIED",
            "media_url": str(evidence.get("media_url", "")), "metadata_url": str(evidence.get("metadata_url", "")),
            "verified_at": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"), "readback": readback,
        }
        self._atomic_json(path, record)
        return path

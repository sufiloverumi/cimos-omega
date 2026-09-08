from __future__ import annotations

import json
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable


@dataclass(frozen=True)
class StagedCompletion:
    key: str
    manifest_path: Path
    media_path: Path
    metadata: dict


class DurableOutbox:
    """Filesystem-backed transactional outbox for rendered completions.

    The outbox is deliberately transport-agnostic: render completion is staged
    durably before any downstream callback. A successful callback is recorded
    with an ack marker. Unacked entries remain replayable and idempotent.
    """

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def key_for(metadata: dict) -> str:
        content_id = str(metadata.get("content_id", "")).strip()
        attempt = metadata.get("attempt")
        if not content_id:
            raise ValueError("content_id is required")
        if attempt is None:
            raise ValueError("attempt is required")
        return f"{content_id}--attempt-{int(attempt)}"

    def _manifest_path(self, key: str) -> Path:
        return self.root / f"{key}.json"

    def _media_path(self, key: str, source: Path | None = None) -> Path:
        suffix = source.suffix if source and source.suffix else ".mp4"
        return self.root / f"{key}{suffix}"

    def _ack_path(self, key: str) -> Path:
        return self.root / f"{key}.ack"

    @staticmethod
    def _atomic_json(path: Path, payload: dict) -> None:
        fd, temp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                json.dump(payload, handle, sort_keys=True, separators=(",", ":"))
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def stage(self, metadata: dict, media_path: str | Path) -> StagedCompletion:
        source = Path(media_path)
        if not source.is_file():
            raise FileNotFoundError(source)
        key = self.key_for(metadata)
        manifest_path = self._manifest_path(key)
        staged_media = self._media_path(key, source)

        if not staged_media.exists():
            temp_media = staged_media.with_name(f".{staged_media.name}.tmp")
            shutil.copyfile(source, temp_media)
            os.replace(temp_media, staged_media)

        payload = dict(metadata)
        payload["durable_key"] = key
        payload["durable_media_name"] = staged_media.name
        if not manifest_path.exists():
            self._atomic_json(manifest_path, payload)

        return self.load(key)

    def load(self, key: str) -> StagedCompletion:
        manifest_path = self._manifest_path(key)
        with manifest_path.open("r", encoding="utf-8") as handle:
            metadata = json.load(handle)
        media_name = metadata.get("durable_media_name") or f"{key}.mp4"
        media_path = self.root / media_name
        if not media_path.is_file():
            raise FileNotFoundError(media_path)
        return StagedCompletion(key, manifest_path, media_path, metadata)

    def acknowledge(self, key: str) -> None:
        staged = self.load(key)
        ack = self._ack_path(key)
        if ack.exists():
            return
        fd, temp_name = tempfile.mkstemp(prefix=f".{ack.name}.", dir=ack.parent)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as handle:
                handle.write(staged.key)
                handle.flush()
                os.fsync(handle.fileno())
            os.replace(temp_name, ack)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

    def pending(self) -> list[StagedCompletion]:
        items: list[StagedCompletion] = []
        for manifest in sorted(self.root.glob("*.json")):
            key = manifest.stem
            if self._ack_path(key).exists():
                continue
            items.append(self.load(key))
        return items


def replay_pending(
    outbox: DurableOutbox,
    deliver: Callable[[dict, Path], None],
) -> list[str]:
    """Replay unacknowledged completions without rerendering.

    Delivery is at-least-once. The caller must use the stable durable/content key
    idempotently downstream. An entry is acknowledged only after ``deliver``
    returns successfully; a raised exception leaves the entry pending for the
    next reconciliation pass.
    """

    acknowledged: list[str] = []
    for staged in outbox.pending():
        deliver(staged.metadata, staged.media_path)
        outbox.acknowledge(staged.key)
        acknowledged.append(staged.key)
    return acknowledged

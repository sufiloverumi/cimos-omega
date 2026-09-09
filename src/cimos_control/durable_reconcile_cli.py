from __future__ import annotations

import os
from pathlib import Path

from .durable_control import DurableOutbox, replay_pending
from .render_cli import _post_completion


def main() -> int:
    root = os.environ.get("CIMOS_DURABLE_OUTBOX_DIR")
    callback_url = os.environ.get("CIMOS_RENDER_COMPLETE_URL")
    secret = os.environ.get("CIMOS_RENDER_SHARED_SECRET")
    if not root:
        raise RuntimeError("CIMOS_DURABLE_OUTBOX_DIR is required")
    if not callback_url:
        raise RuntimeError("CIMOS_RENDER_COMPLETE_URL is required")
    if not secret:
        raise RuntimeError("CIMOS_RENDER_SHARED_SECRET is required")

    outbox = DurableOutbox(Path(root))

    def deliver(metadata: dict, media_path: Path) -> None:
        _post_completion(callback_url, secret, metadata, media_path)

    replay_pending(outbox, deliver)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

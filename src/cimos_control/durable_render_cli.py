from __future__ import annotations

import os
from pathlib import Path

from . import render_cli
from .durable_control import DurableOutbox


def main() -> int:
    root = os.environ.get("CIMOS_DURABLE_OUTBOX_DIR")
    if not root:
        raise RuntimeError("CIMOS_DURABLE_OUTBOX_DIR is required")

    outbox = DurableOutbox(Path(root))
    original_post = render_cli._post_completion

    def durable_post(url: str, secret: str, metadata: dict, file_path: Path) -> None:
        staged = outbox.stage(metadata, file_path)
        original_post(url, secret, staged.metadata, staged.media_path)
        outbox.acknowledge(staged.key)

    render_cli._post_completion = durable_post
    try:
        return render_cli.main()
    finally:
        render_cli._post_completion = original_post


if __name__ == "__main__":
    raise SystemExit(main())

from __future__ import annotations

import os
from pathlib import Path


class AtomicKeyLedger:
    """Filesystem-backed atomic key claim ledger.

    Uses O_EXCL so concurrent workers sharing the same durable directory cannot
    both claim the same key. This is a local/shared-filesystem primitive; callers
    must place the ledger on durable shared storage for cross-run guarantees.
    """

    def __init__(self, root: str | Path):
        self.root = Path(root)
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _normalize(key: str) -> str:
        value = str(key).strip()
        if not value or value in {".", ".."} or "/" in value or "\\" in value or ".." in value:
            raise ValueError("idempotency key must be a non-empty flat key")
        return value

    def _path(self, key: str) -> Path:
        return self.root / f"{self._normalize(key)}.key"

    def claim(self, key: str) -> bool:
        path = self._path(key)
        flags = os.O_CREAT | os.O_EXCL | os.O_WRONLY
        try:
            fd = os.open(path, flags, 0o600)
        except FileExistsError:
            return False
        try:
            os.write(fd, self._normalize(key).encode("utf-8"))
            os.fsync(fd)
        finally:
            os.close(fd)
        return True

    def exists(self, key: str) -> bool:
        return self._path(key).exists()

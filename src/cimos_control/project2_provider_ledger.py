from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import tempfile


@dataclass(frozen=True)
class ProviderPublishEvidence:
    content_id: str
    route_id: str
    provider: str
    provider_identity: str
    provider_post_id: str
    visibility: str
    provider_state: str
    verified_at: str
    idempotent: bool


def _validate(e: ProviderPublishEvidence) -> None:
    required = {
        "content_id": e.content_id,
        "route_id": e.route_id,
        "provider": e.provider,
        "provider_identity": e.provider_identity,
        "provider_post_id": e.provider_post_id,
        "visibility": e.visibility,
        "verified_at": e.verified_at,
    }
    for name, value in required.items():
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} is required")
    if e.provider_state != "PROVIDER_VERIFIED":
        raise ValueError("provider_state must be PROVIDER_VERIFIED")
    if e.idempotent is not True:
        raise ValueError("idempotent must be true")


def write_provider_evidence(root: Path, evidence: ProviderPublishEvidence) -> str:
    _validate(evidence)
    root = Path(root)
    route_dir = root / evidence.route_id
    route_dir.mkdir(parents=True, exist_ok=True)
    path = route_dir / f"{evidence.content_id}.json"

    if path.exists():
        current = json.loads(path.read_text(encoding="utf-8"))
        if current.get("provider_identity") != evidence.provider_identity:
            raise ValueError("PROVIDER_IDENTITY_COLLISION")
        if current.get("provider_post_id") != evidence.provider_post_id:
            raise ValueError("PROVIDER_POST_ID_COLLISION")
        if current.get("provider") != evidence.provider:
            raise ValueError("PROVIDER_COLLISION")
        return "ALREADY_PROVIDER_VERIFIED"

    payload = asdict(evidence)
    payload["schema_version"] = 1
    fd, tmp_name = tempfile.mkstemp(prefix=f".{evidence.content_id}.", suffix=".tmp", dir=str(route_dir))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, indent=2, sort_keys=True)
            handle.write("\n")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_name, path)
    finally:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
    return "PROVIDER_VERIFIED"

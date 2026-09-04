from __future__ import annotations

from dataclasses import dataclass
from typing import Any


class AssetProvenanceError(ValueError):
    pass


_ALLOWED_RIGHTS = {"OWNED", "GENERATED", "LICENSED", "PUBLIC_DOMAIN", "PERMISSION"}


@dataclass(frozen=True)
class AssetProvenance:
    asset_id: str
    rights_basis: str
    source: str
    commercial_use: bool


def validate_asset_provenance(data: dict[str, Any]) -> AssetProvenance:
    if not isinstance(data, dict):
        raise AssetProvenanceError("asset provenance must be an object")
    asset_id = str(data.get("asset_id", "")).strip()
    rights_basis = str(data.get("rights_basis", "")).strip().upper()
    source = str(data.get("source", "")).strip()
    commercial_use = data.get("commercial_use")
    if not asset_id or not source:
        raise AssetProvenanceError("asset_id and source are required")
    if rights_basis not in _ALLOWED_RIGHTS:
        raise AssetProvenanceError("asset rights basis is not approved")
    if commercial_use is not True:
        raise AssetProvenanceError("asset must be cleared for commercial use")
    if bool(data.get("unlicensed_brand_asset", False)):
        raise AssetProvenanceError("unlicensed brand asset is blocked")
    if bool(data.get("recognizable_fictional_character_ip", False)):
        raise AssetProvenanceError("recognizable fictional character IP is blocked")
    return AssetProvenance(asset_id=asset_id, rights_basis=rights_basis, source=source, commercial_use=True)
